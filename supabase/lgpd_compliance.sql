-- =====================================================================
-- LGPD COMPLIANCE EXTENSIONS
-- =====================================================================
-- Extensões de compliance para o sistema de WhatsApp
-- Implementa: Anonimização, Portabilidade, Auditoria, Esquecimento
-- Base Legal: LGPD (Lei 13.709/2018) - Artigos 18, 37, 46
-- =====================================================================

-- =====================================================================
-- AUDITORIA DE ACESSO (Art. 37, LGPD)
-- =====================================================================

-- Tabela de log de acesso aos dados pessoais
CREATE TABLE IF NOT EXISTS public.lgpd_audit_log (
    id SERIAL PRIMARY KEY,
    tabela TEXT NOT NULL,
    operacao TEXT NOT NULL, -- 'SELECT', 'INSERT', 'UPDATE', 'DELETE'
    lead_id UUID REFERENCES public.leads(id) ON DELETE SET NULL,
    usuario TEXT, -- Identificador do usuário/sistema
    ip_origem INET,
    dados_acessados JSONB, -- Quais campos foram acessados
    motivo TEXT, -- Justificativa do acesso
    criado_em TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_lead_id ON public.lgpd_audit_log(lead_id);
CREATE INDEX IF NOT EXISTS idx_audit_tabela ON public.lgpd_audit_log(tabela);
CREATE INDEX IF NOT EXISTS idx_audit_data ON public.lgpd_audit_log(criado_em DESC);

COMMENT ON TABLE public.lgpd_audit_log IS 'Registro de todas operações com dados pessoais (LGPD Art. 37)';

-- =====================================================================
-- FUNÇÃO: ANONIMIZAR LEAD APÓS OPT-OUT (Art. 18, VI)
-- =====================================================================

CREATE OR REPLACE FUNCTION anonimizar_lead_opt_out()
RETURNS TRIGGER AS $$
BEGIN
    -- Quando opt_out = true, anonimizar dados pessoais
    IF NEW.opt_out = true AND (OLD.opt_out IS NULL OR OLD.opt_out = false) THEN
        -- Anonimizar mantendo rastreabilidade
        NEW.nome = 'ANONIMIZADO_' || substring(md5(NEW.telefone) from 1 for 8);
        NEW.email = NULL;
        NEW.telefone = 'REMOVED_' || substring(md5(NEW.telefone) from 1 for 8);
        NEW.data_exclusao_programada = NOW() + INTERVAL '30 days';

        -- Registrar auditoria
        INSERT INTO public.lgpd_audit_log (
            tabela, operacao, lead_id, usuario, motivo, dados_acessados
        ) VALUES (
            'leads',
            'ANONIMIZACAO',
            NEW.id,
            'system_auto',
            'Opt-out do lead - LGPD Art. 18, VI',
            jsonb_build_object('telefone_hash', substring(md5(OLD.telefone) from 1 for 8))
        );
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

CREATE TRIGGER anonimizar_lead_trigger
    BEFORE UPDATE ON public.leads
    FOR EACH ROW
    WHEN (NEW.opt_out = true AND (OLD.opt_out IS NULL OR OLD.opt_out = false))
    EXECUTE FUNCTION anonimizar_lead_opt_out();

COMMENT ON FUNCTION anonimizar_lead_opt_out IS 'Anonimiza automaticamente dados pessoais quando opt_out = true';

-- =====================================================================
-- FUNÇÃO: EXPORTAR DADOS DO LEAD (Art. 18, II - Portabilidade)
-- =====================================================================

CREATE OR REPLACE FUNCTION exportar_dados_lead(p_telefone TEXT)
RETURNS JSONB AS $$
DECLARE
    v_lead_id UUID;
    v_resultado JSONB;
BEGIN
    -- Buscar ID do lead
    SELECT id INTO v_lead_id FROM public.leads WHERE telefone = p_telefone;

    IF v_lead_id IS NULL THEN
        RETURN jsonb_build_object(
            'erro', 'Lead não encontrado',
            'telefone', p_telefone
        );
    END IF;

    -- Registrar acesso (auditoria)
    INSERT INTO public.lgpd_audit_log (
        tabela, operacao, lead_id, usuario, motivo, dados_acessados
    ) VALUES (
        'leads',
        'EXPORTACAO',
        v_lead_id,
        'exportar_dados_lead',
        'Exercício do direito de portabilidade - LGPD Art. 18, II',
        jsonb_build_object('telefone', p_telefone)
    );

    -- Montar JSON completo
    SELECT jsonb_build_object(
        'dados_pessoais', row_to_json(l.*),
        'historico_envios', (
            SELECT jsonb_agg(
                jsonb_build_object(
                    'id', e.id,
                    'mensagem', e.mensagem,
                    'status', e.status_envio,
                    'data_envio', e.enviado_em,
                    'tentativa', e.tentativa
                )
            )
            FROM public.whatsapp_envios e
            WHERE e.lead_id = v_lead_id
        ),
        'consentimento', jsonb_build_object(
            'consentido', l.consentido,
            'data_consentimento', l.data_consentimento,
            'origem', l.origem_consentimento
        ),
        'opt_out_status', jsonb_build_object(
            'opt_out', l.opt_out,
            'data_opt_out', l.data_opt_out
        ),
        'metadata', jsonb_build_object(
            'criado_em', l.criado_em,
            'atualizado_em', l.atualizado_em,
            'data_exportacao', NOW()
        )
    ) INTO v_resultado
    FROM public.leads l
    WHERE l.id = v_lead_id;

    RETURN v_resultado;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON FUNCTION exportar_dados_lead IS 'Exporta todos os dados de um lead em formato JSON (LGPD Art. 18, II)';

-- =====================================================================
-- FUNÇÃO: DELETAR COMPLETAMENTE LEAD (Art. 18, VI - Direito ao Esquecimento)
-- =====================================================================

CREATE OR REPLACE FUNCTION deletar_lead_completo(
    p_telefone TEXT,
    p_motivo TEXT DEFAULT 'Solicitação do titular - LGPD Art. 18, VI'
)
RETURNS JSONB AS $$
DECLARE
    v_lead_id UUID;
    v_nome TEXT;
    v_envios_count INTEGER;
    v_resultado JSONB;
BEGIN
    -- Buscar dados do lead antes de deletar
    SELECT id, nome INTO v_lead_id, v_nome
    FROM public.leads
    WHERE telefone = p_telefone;

    IF v_lead_id IS NULL THEN
        RETURN jsonb_build_object(
            'sucesso', false,
            'erro', 'Lead não encontrado',
            'telefone', p_telefone
        );
    END IF;

    -- Contar envios associados
    SELECT COUNT(*) INTO v_envios_count
    FROM public.whatsapp_envios
    WHERE lead_id = v_lead_id;

    -- Registrar auditoria ANTES de deletar
    INSERT INTO public.lgpd_audit_log (
        tabela, operacao, lead_id, usuario, motivo, dados_acessados
    ) VALUES (
        'leads',
        'DELETE_COMPLETO',
        v_lead_id,
        'deletar_lead_completo',
        p_motivo,
        jsonb_build_object(
            'telefone', p_telefone,
            'nome', v_nome,
            'envios_deletados', v_envios_count
        )
    );

    -- Deletar lead (cascade remove envios automaticamente)
    DELETE FROM public.leads WHERE id = v_lead_id;

    v_resultado := jsonb_build_object(
        'sucesso', true,
        'lead_deletado', jsonb_build_object(
            'id', v_lead_id,
            'nome', v_nome,
            'telefone', p_telefone
        ),
        'envios_deletados', v_envios_count,
        'data_exclusao', NOW(),
        'motivo', p_motivo
    );

    RETURN v_resultado;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON FUNCTION deletar_lead_completo IS 'Deleta completamente um lead e todos dados associados (LGPD Art. 18, VI)';

-- =====================================================================
-- FUNÇÃO: CORRIGIR DADOS DO LEAD (Art. 18, III - Correção)
-- =====================================================================

CREATE OR REPLACE FUNCTION corrigir_dados_lead(
    p_telefone TEXT,
    p_nome TEXT DEFAULT NULL,
    p_email TEXT DEFAULT NULL,
    p_novo_telefone TEXT DEFAULT NULL
)
RETURNS JSONB AS $$
DECLARE
    v_lead_id UUID;
    v_campos_alterados TEXT[] := ARRAY[]::TEXT[];
BEGIN
    -- Buscar lead
    SELECT id INTO v_lead_id FROM public.leads WHERE telefone = p_telefone;

    IF v_lead_id IS NULL THEN
        RETURN jsonb_build_object(
            'sucesso', false,
            'erro', 'Lead não encontrado'
        );
    END IF;

    -- Atualizar campos (somente os fornecidos)
    IF p_nome IS NOT NULL THEN
        UPDATE public.leads SET nome = p_nome WHERE id = v_lead_id;
        v_campos_alterados := array_append(v_campos_alterados, 'nome');
    END IF;

    IF p_email IS NOT NULL THEN
        UPDATE public.leads SET email = p_email WHERE id = v_lead_id;
        v_campos_alterados := array_append(v_campos_alterados, 'email');
    END IF;

    IF p_novo_telefone IS NOT NULL THEN
        UPDATE public.leads SET telefone = p_novo_telefone WHERE id = v_lead_id;
        v_campos_alterados := array_append(v_campos_alterados, 'telefone');
    END IF;

    -- Registrar auditoria
    INSERT INTO public.lgpd_audit_log (
        tabela, operacao, lead_id, usuario, motivo, dados_acessados
    ) VALUES (
        'leads',
        'CORRECAO',
        v_lead_id,
        'corrigir_dados_lead',
        'Exercício do direito de correção - LGPD Art. 18, III',
        jsonb_build_object(
            'campos_alterados', v_campos_alterados,
            'telefone_original', p_telefone
        )
    );

    RETURN jsonb_build_object(
        'sucesso', true,
        'lead_id', v_lead_id,
        'campos_alterados', v_campos_alterados,
        'data_correcao', NOW()
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON FUNCTION corrigir_dados_lead IS 'Corrige dados pessoais do lead (LGPD Art. 18, III)';

-- =====================================================================
-- VIEW: LEADS PARA EXCLUSÃO AUTOMÁTICA
-- =====================================================================

CREATE OR REPLACE VIEW public.lgpd_leads_para_exclusao AS
SELECT
    id,
    nome,
    telefone,
    data_exclusao_programada,
    opt_out,
    data_opt_out,
    atualizado_em,
    CASE
        WHEN data_exclusao_programada IS NOT NULL AND data_exclusao_programada < NOW()
        THEN 'PRONTO_PARA_DELETAR'
        WHEN opt_out = true AND data_opt_out + INTERVAL '30 days' < NOW()
        THEN 'OPT_OUT_EXPIRADO'
        ELSE 'AGUARDANDO'
    END AS status_exclusao
FROM public.leads
WHERE
    (data_exclusao_programada IS NOT NULL AND data_exclusao_programada < NOW())
    OR (opt_out = true AND data_opt_out + INTERVAL '30 days' < NOW());

COMMENT ON VIEW public.lgpd_leads_para_exclusao IS 'Leads prontos para exclusão automática (LGPD Art. 16)';

-- =====================================================================
-- FUNÇÃO: EXECUTAR LIMPEZA AUTOMÁTICA (Data Retention)
-- =====================================================================

CREATE OR REPLACE FUNCTION executar_limpeza_lgpd()
RETURNS JSONB AS $$
DECLARE
    v_leads_deletados INTEGER := 0;
    v_logs_deletados INTEGER := 0;
    v_resultado JSONB;
BEGIN
    -- Deletar leads com data_exclusao_programada vencida
    WITH deletados AS (
        DELETE FROM public.leads
        WHERE data_exclusao_programada IS NOT NULL
          AND data_exclusao_programada < NOW()
        RETURNING id, nome, telefone
    )
    SELECT COUNT(*) INTO v_leads_deletados FROM deletados;

    -- Deletar logs de envio antigos (>90 dias)
    DELETE FROM public.whatsapp_envios
    WHERE enviado_em < NOW() - INTERVAL '90 days'
      AND lead_id NOT IN (SELECT id FROM public.leads);

    GET DIAGNOSTICS v_logs_deletados = ROW_COUNT;

    -- Registrar auditoria da limpeza
    INSERT INTO public.lgpd_audit_log (
        tabela, operacao, usuario, motivo, dados_acessados
    ) VALUES (
        'sistema',
        'LIMPEZA_AUTOMATICA',
        'executar_limpeza_lgpd',
        'Limpeza automática de dados - LGPD Art. 16 (Retenção mínima)',
        jsonb_build_object(
            'leads_deletados', v_leads_deletados,
            'logs_deletados', v_logs_deletados
        )
    );

    v_resultado := jsonb_build_object(
        'sucesso', true,
        'leads_deletados', v_leads_deletados,
        'logs_deletados', v_logs_deletados,
        'data_execucao', NOW()
    );

    RETURN v_resultado;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON FUNCTION executar_limpeza_lgpd IS 'Executa limpeza automática de dados conforme política de retenção';

-- =====================================================================
-- TABELA: HISTÓRICO DE CONSENTIMENTO
-- =====================================================================

CREATE TABLE IF NOT EXISTS public.lgpd_historico_consentimento (
    id SERIAL PRIMARY KEY,
    lead_id UUID NOT NULL REFERENCES public.leads(id) ON DELETE CASCADE,
    consentido BOOLEAN NOT NULL,
    data_alteracao TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    origem TEXT, -- 'formulario', 'whatsapp', 'email', etc
    ip_origem INET,
    user_agent TEXT,
    motivo_revogacao TEXT,
    documento_comprobatorio TEXT -- URL/path do comprovante
);

CREATE INDEX IF NOT EXISTS idx_historico_lead_id ON public.lgpd_historico_consentimento(lead_id);
CREATE INDEX IF NOT EXISTS idx_historico_data ON public.lgpd_historico_consentimento(data_alteracao DESC);

COMMENT ON TABLE public.lgpd_historico_consentimento IS 'Histórico completo de alterações no consentimento (LGPD Art. 8º)';

-- Trigger para registrar mudanças no consentimento
CREATE OR REPLACE FUNCTION registrar_mudanca_consentimento()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.consentido != OLD.consentido THEN
        INSERT INTO public.lgpd_historico_consentimento (
            lead_id, consentido, origem, motivo_revogacao
        ) VALUES (
            NEW.id,
            NEW.consentido,
            COALESCE(NEW.origem_consentimento, 'sistema'),
            CASE WHEN NEW.consentido = false THEN 'Revogação de consentimento' ELSE NULL END
        );
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER registrar_consentimento_trigger
    AFTER UPDATE ON public.leads
    FOR EACH ROW
    WHEN (NEW.consentido IS DISTINCT FROM OLD.consentido)
    EXECUTE FUNCTION registrar_mudanca_consentimento();

-- =====================================================================
-- POLÍTICAS DE ROW LEVEL SECURITY (RLS)
-- =====================================================================

-- Habilitar RLS (IMPORTANTE: executar em produção)
-- ALTER TABLE public.leads ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE public.whatsapp_envios ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE public.lgpd_audit_log ENABLE ROW LEVEL SECURITY;

-- Política: Somente service_role pode acessar
-- CREATE POLICY "service_role_all_access_leads"
-- ON public.leads FOR ALL
-- TO service_role
-- USING (true);

-- CREATE POLICY "service_role_all_access_envios"
-- ON public.whatsapp_envios FOR ALL
-- TO service_role
-- USING (true);

-- CREATE POLICY "service_role_all_access_audit"
-- ON public.lgpd_audit_log FOR ALL
-- TO service_role
-- USING (true);

-- =====================================================================
-- GRANTS DE SEGURANÇA
-- =====================================================================

-- Remover acesso público (anon role)
REVOKE ALL ON public.leads FROM anon;
REVOKE ALL ON public.whatsapp_envios FROM anon;
REVOKE ALL ON public.lgpd_audit_log FROM anon;

-- Conceder apenas ao service_role
GRANT ALL ON public.leads TO service_role;
GRANT ALL ON public.whatsapp_envios TO service_role;
GRANT ALL ON public.lgpd_audit_log TO service_role;

-- =====================================================================
-- QUERIES ÚTEIS PARA COMPLIANCE
-- =====================================================================

-- Ver todos os acessos a dados de um lead específico
-- SELECT * FROM lgpd_audit_log WHERE lead_id = 'UUID_DO_LEAD' ORDER BY criado_em DESC;

-- Ver histórico de consentimento de um lead
-- SELECT * FROM lgpd_historico_consentimento WHERE lead_id = 'UUID_DO_LEAD' ORDER BY data_alteracao DESC;

-- Exportar dados de um lead
-- SELECT exportar_dados_lead('+5565999999999');

-- Deletar completamente um lead
-- SELECT deletar_lead_completo('+5565999999999', 'Solicitação do titular via email');

-- Corrigir dados de um lead
-- SELECT corrigir_dados_lead('+5565999999999', p_nome := 'Nome Correto', p_email := 'novo@email.com');

-- Executar limpeza automática
-- SELECT executar_limpeza_lgpd();

-- Ver leads prontos para exclusão
-- SELECT * FROM lgpd_leads_para_exclusao;

-- =====================================================================
-- FIM DO SCRIPT
-- =====================================================================
