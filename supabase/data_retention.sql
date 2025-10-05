-- =====================================================================
-- POLÍTICA DE RETENÇÃO DE DADOS (LGPD Art. 16)
-- =====================================================================
-- Implementa retenção mínima de dados conforme LGPD
-- Automatiza exclusão de dados após período definido
-- Arquiva dados antes de deletar para compliance
-- =====================================================================

-- =====================================================================
-- TABELA: ARQUIVO DE DADOS DELETADOS
-- =====================================================================

CREATE TABLE IF NOT EXISTS public.lgpd_arquivo_dados_deletados (
    id SERIAL PRIMARY KEY,
    lead_id_original UUID NOT NULL,
    dados_arquivados JSONB NOT NULL,
    motivo_exclusao TEXT NOT NULL,
    data_exclusao TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    retencao_arquivo_ate TIMESTAMPTZ, -- Manter arquivo por X anos (se obrigatório)
    hash_verificacao TEXT, -- Para validar integridade
    usuario_solicitante TEXT
);

CREATE INDEX IF NOT EXISTS idx_arquivo_lead_id ON public.lgpd_arquivo_dados_deletados(lead_id_original);
CREATE INDEX IF NOT EXISTS idx_arquivo_data ON public.lgpd_arquivo_dados_deletados(data_exclusao DESC);

COMMENT ON TABLE public.lgpd_arquivo_dados_deletados IS 'Arquivo de dados deletados para compliance (LGPD Art. 16)';

-- =====================================================================
-- FUNÇÃO: ARQUIVAR ANTES DE DELETAR
-- =====================================================================

CREATE OR REPLACE FUNCTION arquivar_dados_antes_deletar()
RETURNS TRIGGER AS $$
DECLARE
    v_dados_completos JSONB;
    v_hash TEXT;
BEGIN
    -- Montar snapshot completo do lead antes de deletar
    SELECT jsonb_build_object(
        'lead', row_to_json(OLD.*),
        'envios', (
            SELECT jsonb_agg(row_to_json(e.*))
            FROM public.whatsapp_envios e
            WHERE e.lead_id = OLD.id
        ),
        'historico_consentimento', (
            SELECT jsonb_agg(row_to_json(h.*))
            FROM public.lgpd_historico_consentimento h
            WHERE h.lead_id = OLD.id
        )
    ) INTO v_dados_completos;

    -- Calcular hash para verificação de integridade
    v_hash := md5(v_dados_completos::text);

    -- Arquivar
    INSERT INTO public.lgpd_arquivo_dados_deletados (
        lead_id_original,
        dados_arquivados,
        motivo_exclusao,
        retencao_arquivo_ate,
        hash_verificacao,
        usuario_solicitante
    ) VALUES (
        OLD.id,
        v_dados_completos,
        COALESCE(
            CASE
                WHEN OLD.opt_out THEN 'Opt-out do usuário'
                WHEN OLD.data_exclusao_programada IS NOT NULL THEN 'Política de retenção'
                ELSE 'Exclusão manual'
            END,
            'Não especificado'
        ),
        NOW() + INTERVAL '5 years', -- Manter arquivo por 5 anos (ajustar conforme necessidade)
        v_hash,
        current_user
    );

    RETURN OLD;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger para arquivar antes de deletar
CREATE TRIGGER arquivar_antes_deletar_lead
    BEFORE DELETE ON public.leads
    FOR EACH ROW
    EXECUTE FUNCTION arquivar_dados_antes_deletar();

COMMENT ON FUNCTION arquivar_dados_antes_deletar IS 'Arquiva dados antes de deletar (compliance e auditoria)';

-- =====================================================================
-- VIEW: LEADS PRÓXIMOS DA EXCLUSÃO (Alertas)
-- =====================================================================

CREATE OR REPLACE VIEW public.lgpd_leads_alerta_exclusao AS
SELECT
    id,
    nome,
    telefone,
    email,
    data_exclusao_programada,
    CASE
        WHEN data_exclusao_programada - NOW() <= INTERVAL '7 days'
        THEN 'CRITICO_7_DIAS'
        WHEN data_exclusao_programada - NOW() <= INTERVAL '30 days'
        THEN 'AVISO_30_DIAS'
        ELSE 'NORMAL'
    END AS nivel_alerta,
    data_exclusao_programada - NOW() AS tempo_restante,
    opt_out,
    consentido
FROM public.leads
WHERE data_exclusao_programada IS NOT NULL
  AND data_exclusao_programada > NOW()
ORDER BY data_exclusao_programada ASC;

COMMENT ON VIEW public.lgpd_leads_alerta_exclusao IS 'Leads próximos da exclusão automática (alertas)';

-- =====================================================================
-- VIEW: DADOS ANTIGOS PARA LIMPEZA
-- =====================================================================

CREATE OR REPLACE VIEW public.lgpd_dados_para_limpeza AS
SELECT
    'leads' AS tabela,
    COUNT(*) AS registros,
    MIN(data_exclusao_programada) AS proxima_exclusao,
    'Leads com data_exclusao_programada vencida' AS descricao
FROM public.leads
WHERE data_exclusao_programada IS NOT NULL
  AND data_exclusao_programada < NOW()

UNION ALL

SELECT
    'whatsapp_envios',
    COUNT(*),
    MIN(enviado_em),
    'Logs de envio > 90 dias sem lead associado'
FROM public.whatsapp_envios
WHERE enviado_em < NOW() - INTERVAL '90 days'
  AND lead_id NOT IN (SELECT id FROM public.leads)

UNION ALL

SELECT
    'lgpd_audit_log',
    COUNT(*),
    MIN(criado_em),
    'Logs de auditoria > 180 dias'
FROM public.lgpd_audit_log
WHERE criado_em < NOW() - INTERVAL '180 days'

UNION ALL

SELECT
    'lgpd_arquivo_dados_deletados',
    COUNT(*),
    MIN(retencao_arquivo_ate),
    'Arquivos com retenção expirada'
FROM public.lgpd_arquivo_dados_deletados
WHERE retencao_arquivo_ate IS NOT NULL
  AND retencao_arquivo_ate < NOW();

COMMENT ON VIEW public.lgpd_dados_para_limpeza IS 'Resumo de dados prontos para limpeza';

-- =====================================================================
-- FUNÇÃO: EXECUTAR LIMPEZA COMPLETA (Scheduled Job)
-- =====================================================================

CREATE OR REPLACE FUNCTION executar_limpeza_completa(
    p_dry_run BOOLEAN DEFAULT true
)
RETURNS JSONB AS $$
DECLARE
    v_leads_deletados INTEGER := 0;
    v_envios_deletados INTEGER := 0;
    v_audit_deletados INTEGER := 0;
    v_arquivo_deletados INTEGER := 0;
    v_resultado JSONB;
BEGIN
    -- 1. DELETAR LEADS COM DATA_EXCLUSAO_PROGRAMADA VENCIDA
    IF p_dry_run THEN
        SELECT COUNT(*) INTO v_leads_deletados
        FROM public.leads
        WHERE data_exclusao_programada IS NOT NULL
          AND data_exclusao_programada < NOW();
    ELSE
        WITH deletados AS (
            DELETE FROM public.leads
            WHERE data_exclusao_programada IS NOT NULL
              AND data_exclusao_programada < NOW()
            RETURNING id
        )
        SELECT COUNT(*) INTO v_leads_deletados FROM deletados;
    END IF;

    -- 2. LIMPAR LOGS DE ENVIO ANTIGOS (>90 dias, sem lead associado)
    IF p_dry_run THEN
        SELECT COUNT(*) INTO v_envios_deletados
        FROM public.whatsapp_envios
        WHERE enviado_em < NOW() - INTERVAL '90 days'
          AND lead_id NOT IN (SELECT id FROM public.leads);
    ELSE
        DELETE FROM public.whatsapp_envios
        WHERE enviado_em < NOW() - INTERVAL '90 days'
          AND lead_id NOT IN (SELECT id FROM public.leads);

        GET DIAGNOSTICS v_envios_deletados = ROW_COUNT;
    END IF;

    -- 3. LIMPAR LOGS DE AUDITORIA ANTIGOS (>180 dias)
    IF p_dry_run THEN
        SELECT COUNT(*) INTO v_audit_deletados
        FROM public.lgpd_audit_log
        WHERE criado_em < NOW() - INTERVAL '180 days';
    ELSE
        DELETE FROM public.lgpd_audit_log
        WHERE criado_em < NOW() - INTERVAL '180 days';

        GET DIAGNOSTICS v_audit_deletados = ROW_COUNT;
    END IF;

    -- 4. LIMPAR ARQUIVOS COM RETENÇÃO EXPIRADA
    IF p_dry_run THEN
        SELECT COUNT(*) INTO v_arquivo_deletados
        FROM public.lgpd_arquivo_dados_deletados
        WHERE retencao_arquivo_ate IS NOT NULL
          AND retencao_arquivo_ate < NOW();
    ELSE
        DELETE FROM public.lgpd_arquivo_dados_deletados
        WHERE retencao_arquivo_ate IS NOT NULL
          AND retencao_arquivo_ate < NOW();

        GET DIAGNOSTICS v_arquivo_deletados = ROW_COUNT;
    END IF;

    -- 5. REGISTRAR AUDITORIA (somente se não for dry_run)
    IF NOT p_dry_run THEN
        INSERT INTO public.lgpd_audit_log (
            tabela, operacao, usuario, motivo, dados_acessados
        ) VALUES (
            'sistema',
            'LIMPEZA_COMPLETA',
            'executar_limpeza_completa',
            'Limpeza automática de dados - LGPD Art. 16',
            jsonb_build_object(
                'leads_deletados', v_leads_deletados,
                'envios_deletados', v_envios_deletados,
                'audit_deletados', v_audit_deletados,
                'arquivo_deletados', v_arquivo_deletados
            )
        );
    END IF;

    -- Montar resultado
    v_resultado := jsonb_build_object(
        'sucesso', true,
        'dry_run', p_dry_run,
        'leads_deletados', v_leads_deletados,
        'envios_deletados', v_envios_deletados,
        'audit_deletados', v_audit_deletados,
        'arquivo_deletados', v_arquivo_deletados,
        'data_execucao', NOW()
    );

    RETURN v_resultado;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON FUNCTION executar_limpeza_completa IS 'Executa limpeza completa de dados antigos (dry_run: true = simulação)';

-- =====================================================================
-- FUNÇÃO: DEFINIR POLÍTICA DE RETENÇÃO PARA LEAD
-- =====================================================================

CREATE OR REPLACE FUNCTION definir_retencao_lead(
    p_telefone TEXT,
    p_dias INTEGER DEFAULT 730 -- 2 anos padrão
)
RETURNS JSONB AS $$
DECLARE
    v_lead_id UUID;
    v_data_programada TIMESTAMPTZ;
BEGIN
    -- Buscar lead
    SELECT id INTO v_lead_id FROM public.leads WHERE telefone = p_telefone;

    IF v_lead_id IS NULL THEN
        RETURN jsonb_build_object(
            'sucesso', false,
            'erro', 'Lead não encontrado'
        );
    END IF;

    -- Calcular data de exclusão
    v_data_programada := NOW() + (p_dias || ' days')::INTERVAL;

    -- Atualizar
    UPDATE public.leads
    SET data_exclusao_programada = v_data_programada
    WHERE id = v_lead_id;

    -- Registrar auditoria
    INSERT INTO public.lgpd_audit_log (
        tabela, operacao, lead_id, usuario, motivo, dados_acessados
    ) VALUES (
        'leads',
        'DEFINIR_RETENCAO',
        v_lead_id,
        'definir_retencao_lead',
        'Definição de política de retenção',
        jsonb_build_object(
            'telefone', p_telefone,
            'dias_retencao', p_dias,
            'data_exclusao', v_data_programada
        )
    );

    RETURN jsonb_build_object(
        'sucesso', true,
        'lead_id', v_lead_id,
        'data_exclusao_programada', v_data_programada,
        'dias_retencao', p_dias
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON FUNCTION definir_retencao_lead IS 'Define política de retenção para um lead específico';

-- =====================================================================
-- TABELA: CONFIGURAÇÃO DE POLÍTICAS DE RETENÇÃO
-- =====================================================================

CREATE TABLE IF NOT EXISTS public.lgpd_politicas_retencao (
    id SERIAL PRIMARY KEY,
    categoria TEXT NOT NULL UNIQUE, -- 'lead_ativo', 'lead_inativo', 'opt_out', 'envio_log', etc
    dias_retencao INTEGER NOT NULL,
    descricao TEXT,
    ativo BOOLEAN DEFAULT true,
    criado_em TIMESTAMPTZ DEFAULT NOW(),
    atualizado_em TIMESTAMPTZ DEFAULT NOW()
);

INSERT INTO public.lgpd_politicas_retencao (categoria, dias_retencao, descricao)
VALUES
    ('lead_ativo', 730, 'Leads ativos com consentimento: manter por 2 anos'),
    ('lead_inativo', 365, 'Leads inativos sem interação: manter por 1 ano'),
    ('opt_out', 30, 'Leads com opt-out: deletar após 30 dias'),
    ('envio_log', 90, 'Logs de envio WhatsApp: manter por 90 dias'),
    ('audit_log', 180, 'Logs de auditoria: manter por 180 dias'),
    ('arquivo_deletado', 1825, 'Arquivos de dados deletados: manter por 5 anos')
ON CONFLICT (categoria) DO NOTHING;

COMMENT ON TABLE public.lgpd_politicas_retencao IS 'Configuração de políticas de retenção por categoria';

-- =====================================================================
-- FUNÇÃO: APLICAR POLÍTICAS DE RETENÇÃO AUTOMATICAMENTE
-- =====================================================================

CREATE OR REPLACE FUNCTION aplicar_politicas_retencao()
RETURNS JSONB AS $$
DECLARE
    v_politica RECORD;
    v_leads_atualizados INTEGER := 0;
BEGIN
    -- Buscar política para opt-out
    SELECT dias_retencao INTO v_politica
    FROM public.lgpd_politicas_retencao
    WHERE categoria = 'opt_out' AND ativo = true;

    IF FOUND THEN
        UPDATE public.leads
        SET data_exclusao_programada = data_opt_out + (v_politica || ' days')::INTERVAL
        WHERE opt_out = true
          AND data_opt_out IS NOT NULL
          AND (data_exclusao_programada IS NULL
               OR data_exclusao_programada != data_opt_out + (v_politica || ' days')::INTERVAL);

        GET DIAGNOSTICS v_leads_atualizados = ROW_COUNT;
    END IF;

    -- Buscar política para inativos
    SELECT dias_retencao INTO v_politica
    FROM public.lgpd_politicas_retencao
    WHERE categoria = 'lead_inativo' AND ativo = true;

    IF FOUND THEN
        UPDATE public.leads
        SET data_exclusao_programada = atualizado_em + (v_politica || ' days')::INTERVAL
        WHERE consentido = false
          AND whatsapp_ativado = false
          AND data_exclusao_programada IS NULL;

        GET DIAGNOSTICS v_leads_atualizados = v_leads_atualizados + ROW_COUNT;
    END IF;

    RETURN jsonb_build_object(
        'sucesso', true,
        'leads_atualizados', v_leads_atualizados,
        'data_aplicacao', NOW()
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON FUNCTION aplicar_politicas_retencao IS 'Aplica políticas de retenção configuradas aos leads';

-- =====================================================================
-- QUERIES ÚTEIS
-- =====================================================================

-- Ver políticas configuradas
-- SELECT * FROM lgpd_politicas_retencao ORDER BY categoria;

-- Simular limpeza (dry run)
-- SELECT executar_limpeza_completa(true);

-- Executar limpeza real
-- SELECT executar_limpeza_completa(false);

-- Ver leads próximos da exclusão
-- SELECT * FROM lgpd_leads_alerta_exclusao;

-- Ver resumo de dados para limpeza
-- SELECT * FROM lgpd_dados_para_limpeza;

-- Definir retenção para lead específico (365 dias)
-- SELECT definir_retencao_lead('+5565999999999', 365);

-- Aplicar políticas automaticamente
-- SELECT aplicar_politicas_retencao();

-- Ver dados arquivados
-- SELECT * FROM lgpd_arquivo_dados_deletados ORDER BY data_exclusao DESC LIMIT 10;

-- =====================================================================
-- AGENDAR NO CRON/PG_CRON (se disponível)
-- =====================================================================

-- Exemplo com pg_cron (requer extensão)
-- SELECT cron.schedule('limpeza-lgpd-diaria', '0 2 * * *', 'SELECT executar_limpeza_completa(false);');
-- SELECT cron.schedule('aplicar-politicas-retencao', '0 3 * * *', 'SELECT aplicar_politicas_retencao();');

-- =====================================================================
-- FIM DO SCRIPT
-- =====================================================================
