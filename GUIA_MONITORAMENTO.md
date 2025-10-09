# Guia de Monitoramento - Sistema FFGYM

Sistema completo de monitoramento e dashboards para acompanhamento do sistema de reativação WhatsApp.

## 📊 Componentes do Sistema

### 1. Dashboard SQL (Supabase)
**Arquivo:** `C:\Users\Lion\Desktop\FFGYM\supabase\dashboard_queries.sql`

Coleção de queries SQL prontas para análise no Supabase SQL Editor.

#### Como usar:
1. Acesse o Supabase SQL Editor: https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj/sql/new
2. Abra o arquivo `supabase/dashboard_queries.sql`
3. Copie e cole a query desejada
4. Execute (Ctrl+Enter ou botão Run)

#### Queries disponíveis:
- **Visão Geral do Sistema**: Métricas principais em uma única query
- **Taxa de Sucesso**: Análise diária/semanal/mensal
- **Tempo de Resposta WAHA**: Performance da API (requer coluna adicional)
- **Top 10 Erros**: Erros mais comuns para troubleshooting
- **Análise de Horários**: Melhor horário para envios
- **Leads com Múltiplas Falhas**: Problemas recorrentes
- **Crescimento de Base**: Evolução da base de leads
- **Análise de Opt-outs**: Monitoramento LGPD
- **Últimos 50 Envios**: Log detalhado
- **Saúde do Sistema**: Alertas automáticos
- **Performance**: Análise de índices
- **Resumo Executivo**: Relatório semanal completo

#### Exemplo de uso - Query mais útil:

```sql
-- VISÃO GERAL DO SISTEMA
SELECT
    (SELECT COUNT(*) FROM leads) as total_leads,
    (SELECT COUNT(*) FROM leads WHERE consentido = true) as leads_com_consentimento,
    (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = true) as leads_ativados,
    (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = false AND consentido = true AND opt_out = false) as leads_pendentes,
    (SELECT COUNT(*) FROM leads WHERE opt_out = true) as total_opt_outs,
    (SELECT COUNT(*) FROM whatsapp_envios WHERE DATE(enviado_em) = CURRENT_DATE) as envios_hoje,
    (SELECT COUNT(*) FROM whatsapp_envios WHERE status_envio = 'sucesso' AND DATE(enviado_em) = CURRENT_DATE) as sucessos_hoje,
    (SELECT COUNT(*) FROM whatsapp_envios WHERE status_envio = 'falha' AND DATE(enviado_em) = CURRENT_DATE) as falhas_hoje;
```

**Resultado esperado:**
```
total_leads: 150
leads_com_consentimento: 120
leads_ativados: 45
leads_pendentes: 75
total_opt_outs: 3
envios_hoje: 30
sucessos_hoje: 28
falhas_hoje: 2
```

---

### 2. Script de Monitoramento Python
**Arquivo:** `C:\Users\Lion\Desktop\FFGYM\scripts\monitorar_sistema.py`

Script automático que verifica saúde de todos componentes.

#### Instalação:
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
pip install -r requirements.txt
```

#### Uso manual:
```bash
python monitorar_sistema.py
```

#### Saída:
- **Console**: Logs detalhados em tempo real
- **Arquivo JSON**: `scripts/status_sistema.json` (status atual)
- **Arquivo de Log**: `scripts/monitoramento.log` (histórico)

#### Exemplo de saída JSON:
```json
{
  "timestamp": "2025-10-05T14:30:00.123456",
  "componentes": {
    "supabase": {
      "status": "OK",
      "tempo_resposta_ms": 145.23,
      "url": "https://eiqzckhcmmfyddruaxdj.supabase.co"
    },
    "waha": {
      "status": "OK",
      "tempo_resposta_ms": 234.56,
      "session_status": "WORKING",
      "url": "https://your-app.up.railway.app"
    }
  },
  "alertas": [
    {
      "severidade": "AVISO",
      "mensagem": "85 leads pendentes acumulando (limite: 100)",
      "timestamp": "2025-10-05T14:30:00.123456"
    }
  ],
  "metricas": {
    "leads": {
      "total": 150,
      "ativados": 45,
      "pendentes": 85,
      "opt_outs": 3
    },
    "envios_hoje": {
      "total": 30,
      "sucessos": 28,
      "falhas": 2,
      "taxa_sucesso_pct": 93.33
    },
    "ultimo_envio": "2025-10-05T09:15:00.000Z"
  },
  "saude_geral": "OK"
}
```

#### Códigos de saída:
- `0`: OK - Sistema saudável
- `1`: CRÍTICO - Componente principal falhou
- `2`: AVISO - Sistema operacional mas com alertas

#### Agendamento automático (Windows Task Scheduler):

Criar arquivo `C:\Users\Lion\Desktop\FFGYM\scripts\executar_monitor.bat`:
```batch
@echo off
cd /d C:\Users\Lion\Desktop\FFGYM\scripts
python monitorar_sistema.py
```

**Agendar no Task Scheduler:**
1. Abra Task Scheduler (taskschd.msc)
2. Criar Tarefa Básica
3. Nome: "FFGYM - Monitoramento Sistema"
4. Gatilho: Diariamente, repetir a cada 5 minutos por 24 horas
5. Ação: Executar `executar_monitor.bat`

#### Thresholds de alerta (customizáveis no script):
```python
TAXA_ERRO_CRITICA = 20.0  # %
TEMPO_SEM_ENVIO_HORAS = 26  # horas
LEADS_PENDENTES_ALERTA = 100
TEMPO_RESPOSTA_WAHA_MS = 5000  # ms
```

---

### 3. Dashboard Web (HTML/CSS/JS)
**Arquivo:** `C:\Users\Lion\Desktop\FFGYM\web\dashboard.html`

Interface web interativa para visualização de métricas.

#### Como acessar:
1. **Opção 1 - Abrir diretamente no navegador:**
   - Abra o arquivo: `C:\Users\Lion\Desktop\FFGYM\web\dashboard.html`
   - Funciona offline, sem servidor necessário

2. **Opção 2 - Servir via Python (recomendado):**
   ```bash
   cd C:\Users\Lion\Desktop\FFGYM\web
   python -m http.server 8080
   ```
   - Acesse: http://localhost:8080/dashboard.html

3. **Opção 3 - Deploy no Netlify/Vercel (produção):**
   - Faça upload da pasta `web/` para hospedagem estática gratuita

#### Primeira configuração:
1. Abra o dashboard
2. Preencha:
   - **URL do Supabase**: `https://eiqzckhcmmfyddruaxdj.supabase.co`
   - **Chave Anon**: (encontre em Supabase > Settings > API > anon key)
3. Clique em "Salvar e Conectar"
4. As credenciais são salvas localmente (localStorage do navegador)

**IMPORTANTE:** Use a chave `anon` (não `service_role`) para segurança.

#### Recursos do Dashboard:

##### Cards de Métricas:
- **Total de Leads**: Base completa
- **Ativados**: Leads que receberam WhatsApp
- **Pendentes**: Aguardando envio
- **Envios Hoje**: Mensagens processadas hoje

##### Gráfico de Envios:
- Últimos 7 dias
- Sucessos vs. Falhas
- Exportar como PNG

##### Tabela de Últimos Envios:
- 10 envios mais recentes
- Nome, telefone, status, tentativa
- Atualização em tempo real

##### Botão "Executar Envio Agora":
- (Placeholder - executar manualmente via terminal)

##### Auto-refresh:
- Atualiza a cada 5 minutos automaticamente

#### Screenshot simulado (texto):
```
┌─────────────────────────────────────────────────────────────┐
│ 📊 Dashboard FFGYM              [🟢 Sistema Operacional] [🔄]│
└─────────────────────────────────────────────────────────────┘

┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
│👥       │ │✅       │ │⏳       │ │📱       │
│  150    │ │   45    │ │   85    │ │   30    │
│Total    │ │Ativados │ │Pendentes│ │Hoje     │
│Leads    │ │30% base │ │         │ │93% OK   │
└─────────┘ └─────────┘ └─────────┘ └─────────┘

┌─────────────────────────────────────────────────────────────┐
│ 📈 Envios por Dia (Últimos 7 dias)           [📊 Exportar]  │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  30 ┤                           ██                           │
│  25 ┤                     ██    ██                           │
│  20 ┤               ██    ██    ██                           │
│  15 ┤         ██    ██    ██    ██    ██                     │
│  10 ┤   ██    ██    ██    ██    ██    ██    ██              │
│   5 ┤   ██    ██    ██    ██    ██    ██    ██              │
│   0 └───┴─────┴─────┴─────┴─────┴─────┴─────┴──────         │
│      29/09 30/09 01/10 02/10 03/10 04/10 05/10              │
│                                                              │
│      ██ Sucessos   ██ Falhas                                │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ 📝 Últimos 10 Envios                   [▶️ Executar Agora]  │
├─────────────────────────────────────────────────────────────┤
│ Data/Hora         │ Nome      │ Telefone      │ Status│Tent │
├───────────────────┼───────────┼───────────────┼───────┼─────┤
│ 05/10 09:15:23   │ João      │ +5565999...   │[✓]    │  1  │
│ 05/10 09:15:10   │ Maria     │ +5565998...   │[✓]    │  1  │
│ 05/10 09:14:55   │ Pedro     │ +5565997...   │[✗]    │  2  │
│ ...                                                          │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔔 Sistema de Alertas

### Alertas Automáticos Detectados:

| Alerta | Severidade | Condição | Ação Recomendada |
|--------|------------|----------|------------------|
| Taxa de erro alta | CRÍTICO | > 20% de falhas hoje | Verificar logs WAHA, reiniciar sessão |
| WAHA não responde | CRÍTICO | API timeout/erro | Verificar Railway, rescanear QR |
| Supabase offline | CRÍTICO | Conexão falhou | Verificar credenciais, status Supabase |
| Nenhum envio hoje | AVISO | Nenhum registro após 10h | Executar script manualmente |
| Leads pendentes | AVISO | > 100 leads aguardando | Aumentar limite diário ou executar extra |
| Tempo resposta alto | AVISO | WAHA > 5 segundos | Verificar recursos Railway |
| Sessão WAHA parada | AVISO | Status != WORKING | Rescanear QR code |

### Como reagir a alertas:

#### Taxa de erro alta (>20%)
```bash
# 1. Ver últimos erros
# Execute no Supabase SQL Editor:
SELECT * FROM whatsapp_envios
WHERE status_envio = 'falha'
ORDER BY enviado_em DESC LIMIT 10;

# 2. Verificar WAHA
curl https://your-railway-url.up.railway.app/api/sessions/default

# 3. Se necessário, reiniciar WAHA
# Railway Dashboard > Restart
```

#### WAHA não responde
```bash
# 1. Verificar Railway logs
# Railway Dashboard > View Logs

# 2. Verificar sessão WhatsApp
# Se expirou, rescanear QR code nos logs

# 3. Testar health
curl https://your-railway-url.up.railway.app/health
```

#### Leads pendentes acumulando
```bash
# Executar envio extra (cuidado com limite diário)
cd C:\Users\Lion\Desktop\FFGYM\scripts
python enviar_diario.py
```

---

## 📈 Métricas e KPIs

### KPIs Principais:
1. **Taxa de Ativação**: `leads_ativados / total_leads * 100`
   - Meta: > 30% em 30 dias

2. **Taxa de Sucesso de Envio**: `sucessos / total_envios * 100`
   - Meta: > 90%

3. **Taxa de Opt-out**: `opt_outs / leads_ativados * 100`
   - Meta: < 5%

4. **Tempo Médio de Resposta WAHA**:
   - Meta: < 2 segundos

### Relatórios Recomendados:

#### Diário (todo dia 10h):
```sql
-- Resumo do dia anterior
SELECT
    DATE(enviado_em) as data,
    COUNT(*) as total,
    COUNT(*) FILTER (WHERE status_envio = 'sucesso') as sucessos,
    ROUND(COUNT(*) FILTER (WHERE status_envio = 'sucesso') * 100.0 / COUNT(*), 2) as taxa_sucesso
FROM whatsapp_envios
WHERE DATE(enviado_em) = CURRENT_DATE - INTERVAL '1 day'
GROUP BY DATE(enviado_em);
```

#### Semanal (segunda-feira):
```sql
-- Use a query "Resumo Executivo" do dashboard_queries.sql
```

#### Mensal:
```sql
-- Taxa de crescimento
SELECT
    DATE_TRUNC('month', criado_em) as mes,
    COUNT(*) as novos_leads,
    SUM(COUNT(*)) OVER (ORDER BY DATE_TRUNC('month', criado_em)) as total_acumulado
FROM leads
GROUP BY DATE_TRUNC('month', criado_em)
ORDER BY mes DESC
LIMIT 6;
```

---

## 🛠️ Troubleshooting

### Dashboard web não carrega dados

**Problema:** "Erro ao carregar dados: Failed to fetch"

**Soluções:**
1. Verificar credenciais Supabase (URL e chave anon)
2. Verificar se Supabase está ativo (https://status.supabase.com)
3. Verificar console do navegador (F12) para erros CORS
4. Limpar localStorage e reconfigurar:
   ```javascript
   // Console do navegador (F12)
   localStorage.clear();
   location.reload();
   ```

### Script de monitoramento falha

**Problema:** `ModuleNotFoundError: No module named 'supabase'`

**Solução:**
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
pip install -r requirements.txt
```

**Problema:** "Supabase Unauthorized"

**Solução:**
- Verificar `.env` tem `SUPABASE_SERVICE_ROLE` (não anon)
- Verificar sem espaços em branco nas variáveis

### Queries SQL muito lentas

**Solução:**
```sql
-- Verificar se índices existem
SELECT tablename, indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'public'
AND tablename IN ('leads', 'whatsapp_envios');

-- Se necessário, recriar índices (já inclusos no schema.sql)
```

---

## 🚀 Melhorias Futuras

### Curto prazo:
- [ ] Adicionar coluna `tempo_resposta_ms` em `whatsapp_envios`
- [ ] Implementar webhook para processar "PARAR" (opt-out automático)
- [ ] Notificações por email em alertas CRÍTICOS

### Médio prazo:
- [ ] Dashboard com autenticação (Supabase Auth)
- [ ] Gráficos de tempo real (WebSocket)
- [ ] Exportação de relatórios em PDF
- [ ] Integração com Telegram para alertas

### Longo prazo:
- [ ] Machine Learning para prever melhor horário de envio
- [ ] A/B testing de templates de mensagem
- [ ] Dashboard mobile (PWA)

---

## 📝 Checklist de Monitoramento Diário

Use esta checklist para garantir saúde do sistema:

- [ ] **09:00** - Verificar se script diário executou
- [ ] **09:05** - Abrir dashboard web, verificar métricas
- [ ] **09:10** - Executar query "Visão Geral" no Supabase
- [ ] **09:15** - Verificar alertas em `status_sistema.json`
- [ ] **09:20** - Se taxa erro > 10%, investigar logs
- [ ] **17:00** - Revisar relatório do dia (query diária)

---

## 📞 Suporte

Para problemas técnicos:
1. Verificar logs: `scripts/monitoramento.log`
2. Executar monitoramento manual: `python monitorar_sistema.py`
3. Consultar documentação principal: `COMECE_AQUI.md`
4. Verificar status componentes: `status_sistema.json`

---

**Última atualização:** 2025-10-05
**Versão:** 1.0
