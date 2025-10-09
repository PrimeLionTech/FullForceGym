-- ========================================
-- DASHBOARD QUERIES - Sistema de Monitoramento FFGYM
-- ========================================
-- Queries úteis para monitoramento do sistema de reativação WhatsApp
-- Execute no Supabase SQL Editor: https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj/sql

-- ========================================
-- 1. VISÃO GERAL DO SISTEMA
-- ========================================
-- Dashboard principal com métricas essenciais
SELECT
    (SELECT COUNT(*) FROM leads) as total_leads,
    (SELECT COUNT(*) FROM leads WHERE consentido = true) as leads_com_consentimento,
    (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = true) as leads_ativados,
    (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = false AND consentido = true AND opt_out = false) as leads_pendentes,
    (SELECT COUNT(*) FROM leads WHERE opt_out = true) as total_opt_outs,
    (SELECT COUNT(*) FROM whatsapp_envios WHERE DATE(enviado_em) = CURRENT_DATE) as envios_hoje,
    (SELECT COUNT(*) FROM whatsapp_envios WHERE status_envio = 'sucesso' AND DATE(enviado_em) = CURRENT_DATE) as sucessos_hoje,
    (SELECT COUNT(*) FROM whatsapp_envios WHERE status_envio = 'falha' AND DATE(enviado_em) = CURRENT_DATE) as falhas_hoje;


-- ========================================
-- 2. TAXA DE SUCESSO - ANÁLISE TEMPORAL
-- ========================================

-- Taxa de sucesso HOJE
SELECT
    status_envio,
    COUNT(*) as total,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentual
FROM whatsapp_envios
WHERE DATE(enviado_em) = CURRENT_DATE
GROUP BY status_envio
ORDER BY total DESC;

-- Taxa de sucesso ÚLTIMOS 7 DIAS
SELECT
    DATE(enviado_em) as data,
    COUNT(*) as total_envios,
    COUNT(*) FILTER (WHERE status_envio = 'sucesso') as sucessos,
    COUNT(*) FILTER (WHERE status_envio = 'falha') as falhas,
    ROUND(COUNT(*) FILTER (WHERE status_envio = 'sucesso') * 100.0 / COUNT(*), 2) as taxa_sucesso_pct
FROM whatsapp_envios
WHERE enviado_em >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY DATE(enviado_em)
ORDER BY data DESC;

-- Taxa de sucesso ÚLTIMOS 30 DIAS (mensal)
SELECT
    DATE_TRUNC('week', enviado_em) as semana,
    COUNT(*) as total_envios,
    COUNT(*) FILTER (WHERE status_envio = 'sucesso') as sucessos,
    COUNT(*) FILTER (WHERE status_envio = 'falha') as falhas,
    ROUND(COUNT(*) FILTER (WHERE status_envio = 'sucesso') * 100.0 / COUNT(*), 2) as taxa_sucesso_pct
FROM whatsapp_envios
WHERE enviado_em >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY DATE_TRUNC('week', enviado_em)
ORDER BY semana DESC;


-- ========================================
-- 3. TEMPO MÉDIO DE RESPOSTA WAHA
-- ========================================
-- Análise de performance do WAHA API
-- (Requer adicionar coluna tempo_resposta_ms na tabela whatsapp_envios)
-- ALTER TABLE whatsapp_envios ADD COLUMN IF NOT EXISTS tempo_resposta_ms INTEGER;

-- Se a coluna existir, use esta query:
-- SELECT
--     DATE(enviado_em) as data,
--     AVG(tempo_resposta_ms) as tempo_medio_ms,
--     MIN(tempo_resposta_ms) as tempo_minimo_ms,
--     MAX(tempo_resposta_ms) as tempo_maximo_ms,
--     PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY tempo_resposta_ms) as p95_ms
-- FROM whatsapp_envios
-- WHERE enviado_em >= CURRENT_DATE - INTERVAL '7 days'
-- AND tempo_resposta_ms IS NOT NULL
-- GROUP BY DATE(enviado_em)
-- ORDER BY data DESC;


-- ========================================
-- 4. TOP 10 ERROS MAIS COMUNS
-- ========================================
SELECT
    COALESCE(codigo_erro, 'Erro sem código') as tipo_erro,
    COUNT(*) as total_ocorrencias,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM whatsapp_envios WHERE status_envio = 'falha'), 2) as percentual_do_total,
    MAX(enviado_em) as ultima_ocorrencia,
    -- Exemplo de mensagem de erro
    (SELECT resposta FROM whatsapp_envios WHERE codigo_erro = tipo_erro OR (codigo_erro IS NULL AND tipo_erro = 'Erro sem código') LIMIT 1) as exemplo_resposta
FROM whatsapp_envios
WHERE status_envio = 'falha'
GROUP BY tipo_erro
ORDER BY total_ocorrencias DESC
LIMIT 10;


-- ========================================
-- 5. ANÁLISE DE HORÁRIOS - MELHOR TAXA DE ENTREGA
-- ========================================
-- Identifica em quais horários há maior taxa de sucesso
SELECT
    EXTRACT(HOUR FROM enviado_em) as hora_do_dia,
    COUNT(*) as total_envios,
    COUNT(*) FILTER (WHERE status_envio = 'sucesso') as sucessos,
    ROUND(COUNT(*) FILTER (WHERE status_envio = 'sucesso') * 100.0 / COUNT(*), 2) as taxa_sucesso_pct
FROM whatsapp_envios
WHERE enviado_em >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY EXTRACT(HOUR FROM enviado_em)
HAVING COUNT(*) >= 5  -- Mínimo de 5 envios para ter amostra significativa
ORDER BY taxa_sucesso_pct DESC;


-- ========================================
-- 6. LEADS COM MÚLTIPLAS FALHAS
-- ========================================
-- Identifica leads problemáticos que falharam múltiplas vezes
SELECT
    l.id,
    l.nome,
    l.telefone,
    l.origem_consentimento,
    COUNT(e.id) as total_tentativas,
    COUNT(e.id) FILTER (WHERE e.status_envio = 'falha') as total_falhas,
    MAX(e.enviado_em) as ultima_tentativa,
    ARRAY_AGG(DISTINCT e.codigo_erro) FILTER (WHERE e.codigo_erro IS NOT NULL) as erros_unicos
FROM leads l
INNER JOIN whatsapp_envios e ON e.lead_id = l.id
WHERE e.status_envio = 'falha'
GROUP BY l.id, l.nome, l.telefone, l.origem_consentimento
HAVING COUNT(e.id) >= 2  -- 2 ou mais falhas
ORDER BY total_falhas DESC, ultima_tentativa DESC
LIMIT 20;


-- ========================================
-- 7. CRESCIMENTO DE BASE AO LONGO DO TEMPO
-- ========================================
-- Análise de crescimento da base de leads
SELECT
    DATE(criado_em) as data,
    COUNT(*) as novos_leads,
    SUM(COUNT(*)) OVER (ORDER BY DATE(criado_em)) as total_acumulado,
    COUNT(*) FILTER (WHERE consentido = true) as novos_com_consentimento
FROM leads
WHERE criado_em >= CURRENT_DATE - INTERVAL '90 days'
GROUP BY DATE(criado_em)
ORDER BY data DESC;


-- ========================================
-- 8. ANÁLISE DE OPT-OUTS
-- ========================================
-- Monitoramento de cancelamentos (LGPD)
SELECT
    DATE(data_opt_out) as data,
    COUNT(*) as total_opt_outs,
    ARRAY_AGG(origem_consentimento) as origens,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = true), 2) as taxa_opt_out_pct
FROM leads
WHERE opt_out = true
AND data_opt_out >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY DATE(data_opt_out)
ORDER BY data DESC;


-- ========================================
-- 9. ÚLTIMOS 50 ENVIOS (LOG DETALHADO)
-- ========================================
SELECT
    e.id,
    e.enviado_em,
    l.nome,
    l.telefone,
    e.status_envio,
    e.codigo_erro,
    LEFT(e.mensagem, 50) || '...' as preview_mensagem,
    e.tentativa
FROM whatsapp_envios e
INNER JOIN leads l ON l.id = e.lead_id
ORDER BY e.enviado_em DESC
LIMIT 50;


-- ========================================
-- 10. SAÚDE DO SISTEMA - ALERTAS
-- ========================================
-- Query para detectar problemas que precisam de atenção
SELECT
    'Taxa de erro alta' as alerta,
    'CRÍTICO' as severidade,
    CONCAT(
        'Taxa de erro hoje: ',
        ROUND(
            COUNT(*) FILTER (WHERE status_envio = 'falha' AND DATE(enviado_em) = CURRENT_DATE) * 100.0 /
            NULLIF(COUNT(*) FILTER (WHERE DATE(enviado_em) = CURRENT_DATE), 0),
            2
        ),
        '% (esperado < 20%)'
    ) as detalhes
FROM whatsapp_envios
WHERE (
    COUNT(*) FILTER (WHERE status_envio = 'falha' AND DATE(enviado_em) = CURRENT_DATE) * 100.0 /
    NULLIF(COUNT(*) FILTER (WHERE DATE(enviado_em) = CURRENT_DATE), 0)
) > 20

UNION ALL

SELECT
    'Nenhum envio hoje' as alerta,
    'AVISO' as severidade,
    'Script diário pode não ter executado hoje' as detalhes
WHERE NOT EXISTS (
    SELECT 1 FROM whatsapp_envios WHERE DATE(enviado_em) = CURRENT_DATE
)

UNION ALL

SELECT
    'Leads pendentes acumulando' as alerta,
    'AVISO' as severidade,
    CONCAT(
        (SELECT COUNT(*) FROM leads WHERE consentido = true AND whatsapp_ativado = false AND opt_out = false),
        ' leads aguardando envio'
    ) as detalhes
WHERE (SELECT COUNT(*) FROM leads WHERE consentido = true AND whatsapp_ativado = false AND opt_out = false) > 100;


-- ========================================
-- 11. PERFORMANCE QUERY - ANÁLISE DE ÍNDICES
-- ========================================
-- Verifica se os índices estão sendo utilizados corretamente
SELECT
    schemaname,
    tablename,
    indexname,
    idx_scan as total_index_scans,
    idx_tup_read as total_tuples_read,
    idx_tup_fetch as total_tuples_fetched
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
AND tablename IN ('leads', 'whatsapp_envios')
ORDER BY idx_scan DESC;


-- ========================================
-- 12. RESUMO EXECUTIVO (PARA RELATÓRIOS)
-- ========================================
-- Query completa para geração de relatório semanal
WITH metricas_periodo AS (
    SELECT
        COUNT(DISTINCT DATE(enviado_em)) as dias_ativos,
        COUNT(*) as total_envios,
        COUNT(*) FILTER (WHERE status_envio = 'sucesso') as total_sucessos,
        COUNT(*) FILTER (WHERE status_envio = 'falha') as total_falhas,
        COUNT(DISTINCT lead_id) as leads_unicos_contatados
    FROM whatsapp_envios
    WHERE enviado_em >= CURRENT_DATE - INTERVAL '7 days'
),
metricas_leads AS (
    SELECT
        COUNT(*) as total_leads_base,
        COUNT(*) FILTER (WHERE consentido = true) as leads_consentidos,
        COUNT(*) FILTER (WHERE whatsapp_ativado = true) as leads_ativados,
        COUNT(*) FILTER (WHERE opt_out = true) as leads_opt_out
    FROM leads
)
SELECT
    'Relatório Semanal - ' || TO_CHAR(CURRENT_DATE, 'DD/MM/YYYY') as titulo,
    json_build_object(
        'periodo', '7 dias',
        'dias_ativos', mp.dias_ativos,
        'total_envios', mp.total_envios,
        'taxa_sucesso', ROUND(mp.total_sucessos * 100.0 / NULLIF(mp.total_envios, 0), 2) || '%',
        'leads_contatados', mp.leads_unicos_contatados,
        'base_total', ml.total_leads_base,
        'leads_ativados', ml.leads_ativados,
        'taxa_ativacao', ROUND(ml.leads_ativados * 100.0 / NULLIF(ml.leads_consentidos, 0), 2) || '%',
        'opt_outs', ml.leads_opt_out
    ) as metricas
FROM metricas_periodo mp
CROSS JOIN metricas_leads ml;


-- ========================================
-- VIEWS MATERIALIZADAS (OPCIONAL - PERFORMANCE)
-- ========================================
-- Para dashboards com muito acesso, considere criar views materializadas
-- que atualizam periodicamente (ex: a cada 1 hora via cron)

-- CREATE MATERIALIZED VIEW IF NOT EXISTS mv_dashboard_diario AS
-- SELECT
--     DATE(enviado_em) as data,
--     COUNT(*) as total_envios,
--     COUNT(*) FILTER (WHERE status_envio = 'sucesso') as sucessos,
--     COUNT(*) FILTER (WHERE status_envio = 'falha') as falhas,
--     ROUND(COUNT(*) FILTER (WHERE status_envio = 'sucesso') * 100.0 / COUNT(*), 2) as taxa_sucesso
-- FROM whatsapp_envios
-- GROUP BY DATE(enviado_em);

-- CREATE UNIQUE INDEX ON mv_dashboard_diario (data);

-- Para atualizar a view:
-- REFRESH MATERIALIZED VIEW CONCURRENTLY mv_dashboard_diario;
