# ✅ Checklist de Segurança e LGPD

## Sistema de Reativação WhatsApp - Full Force Gym

**Data:** 05/10/2025
**Status:** 🟡 EM PROGRESSO

---

## 🔴 URGENTE (Próximos 7 dias)

### Segurança Crítica

- [ ] **Credenciais Expostas** 🔴
  - [ ] Acessar Supabase Dashboard > Settings > API
  - [ ] Clicar em "Rotate" para `service_role` key
  - [ ] Copiar nova key
  - [ ] Atualizar `.env` local (NÃO COMMITAR)
  - [ ] Atualizar Railway Environment Variables
  - [ ] Executar:
    ```bash
    git rm --cached scripts/.env
    echo "scripts/.env" >> .gitignore
    echo "ops/.env" >> .gitignore
    git commit -m "security: Remove exposed credentials"
    git push
    ```
  - [ ] Verificar: `git ls-files | grep .env` (deve retornar vazio)

- [ ] **SQL Injection - processar_inativos.py** 🔴
  - [ ] Abrir: `C:\Users\Lion\Desktop\FFGYM\scripts\processar_inativos.py`
  - [ ] Localizar linhas 134-140
  - [ ] Substituir concatenação SQL por:
    ```python
    from supabase import create_client

    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    for idx, row in df.iterrows():
        lead_data = {
            'nome': row['nome'],
            'telefone': row['telefone_normalizado'],
            'email': row.get('email'),
            'consentido': True,
            'data_consentimento': datetime.now().isoformat(),
            'origem_consentimento': 'planilha_inativos'
        }

        supabase.table('leads').upsert(
            lead_data,
            on_conflict='telefone'
        ).execute()
    ```
  - [ ] Testar: `python scripts/processar_inativos.py`
  - [ ] Validar importação no Supabase

- [ ] **Habilitar Row Level Security (RLS)** 🟠
  - [ ] Acessar: https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/sql/new
  - [ ] Colar e executar:
    ```sql
    -- Habilitar RLS
    ALTER TABLE public.leads ENABLE ROW LEVEL SECURITY;
    ALTER TABLE public.whatsapp_envios ENABLE ROW LEVEL SECURITY;
    ALTER TABLE public.lgpd_audit_log ENABLE ROW LEVEL SECURITY;

    -- Políticas
    CREATE POLICY "service_role_leads" ON leads FOR ALL TO service_role USING (true);
    CREATE POLICY "service_role_envios" ON whatsapp_envios FOR ALL TO service_role USING (true);
    CREATE POLICY "service_role_audit" ON lgpd_audit_log FOR ALL TO service_role USING (true);

    -- Revogar acesso público
    REVOKE ALL ON public.leads FROM anon;
    REVOKE ALL ON public.whatsapp_envios FROM anon;
    ```
  - [ ] Testar: `python scripts/validar_sistema.py`

- [ ] **Remover Números Hardcoded** 🟠
  - [ ] Editar: `scripts/teste_envio.py` (linha 22)
    ```python
    # ANTES:
    NUMERO_TESTE = '5566999301589'

    # DEPOIS:
    NUMERO_TESTE = os.getenv('NUMERO_TESTE', '5565999999999')
    ```
  - [ ] Editar: `scripts/enviar_teste_para_mim.py` (linha 24)
    ```python
    # ANTES:
    MEU_NUMERO = '5566999301589'

    # DEPOIS:
    if __name__ == '__main__':
        numero = input("Digite seu número (+5565XXXXXXXXX): ")
        # ... usar variável numero
    ```
  - [ ] Adicionar ao `.env`:
    ```bash
    NUMERO_TESTE=+5565999999999  # Número genérico para testes
    ```

---

## 🟠 IMPORTANTE (Próximos 30 dias)

### Processos LGPD

- [ ] **Executar SQL de Compliance**
  - [ ] Acessar: https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/sql/new
  - [ ] Executar: `supabase/lgpd_compliance.sql` (completo)
  - [ ] Executar: `supabase/data_retention.sql` (completo)
  - [ ] Verificar tabelas criadas:
    ```sql
    SELECT table_name FROM information_schema.tables
    WHERE table_schema = 'public'
    AND table_name LIKE 'lgpd%';
    ```
  - [ ] Deve retornar:
    - `lgpd_audit_log`
    - `lgpd_historico_consentimento`
    - `lgpd_arquivo_dados_deletados`
    - `lgpd_politicas_retencao`

- [ ] **Testar Scripts de Compliance**
  - [ ] Exportar dados (portabilidade):
    ```bash
    python scripts/exportar_dados_lead.py +5565999999999
    ```
  - [ ] Verificar arquivo gerado em: `exports/lead_*.json`
  - [ ] Processar opt-out manual:
    ```bash
    python scripts/processar_opt_out.py manual +5565999999999
    ```
  - [ ] Verificar anonimização no banco:
    ```sql
    SELECT nome, telefone, opt_out FROM leads WHERE opt_out = true;
    ```

- [ ] **Implementar Webhook de Opt-out**
  - [ ] Criar endpoint (Node.js/Express ou Python Flask):
    ```javascript
    app.post('/webhook/waha', async (req, res) => {
        const { chatId, body } = req.body;

        if (/PARAR|STOP|CANCELAR/i.test(body)) {
            const telefone = '+' + chatId.replace('@c.us', '');
            await supabase.rpc('opt_out_lead', { p_telefone: telefone });
            await waha.sendText({
                chatId,
                text: 'Você foi removido. Dados anonimizados.'
            });
        }

        res.sendStatus(200);
    });
    ```
  - [ ] Deploy do endpoint
  - [ ] Configurar webhook no WAHA:
    ```bash
    curl -X POST https://lionalpha.up.railway.app/api/webhooks \
      -H "X-Api-Key: $WAHA_API_KEY" \
      -H "Content-Type: application/json" \
      -d '{
        "url": "https://seu-servidor.com/webhook/waha",
        "events": ["message"],
        "session": "default"
      }'
    ```
  - [ ] Testar enviando "PARAR" via WhatsApp

- [ ] **Sanitização de Entrada**
  - [ ] Criar função em `scripts/utils.py`:
    ```python
    import html
    import re

    def sanitizar_texto(texto: str, max_length: int = 100) -> str:
        if not texto:
            return 'N/A'
        texto = html.escape(str(texto))
        if len(texto) > max_length:
            texto = texto[:max_length] + '...'
        return texto

    def validar_email(email: str) -> bool:
        if not email:
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    ```
  - [ ] Usar em todos os scripts:
    ```python
    from utils import sanitizar_texto, validar_email

    mensagem = MENSAGEM_TEMPLATE.format(
        nome=sanitizar_texto(lead['nome']),
        data_consentimento=data_consent
    )
    ```

- [ ] **Rate Limiting Robusto**
  - [ ] Criar tabela de controle:
    ```sql
    CREATE TABLE execucoes_diarias (
        data DATE PRIMARY KEY,
        quantidade INTEGER DEFAULT 0,
        criado_em TIMESTAMPTZ DEFAULT NOW()
    );
    ```
  - [ ] Adicionar verificação em `enviar_diario.py`:
    ```python
    def verificar_rate_limit():
        hoje = datetime.now().date()
        result = supabase.table('execucoes_diarias').select('*').eq('data', hoje).execute()

        if result.data and result.data[0]['quantidade'] >= 1:
            print("[ERRO] Já executado hoje. Limite: 1x/dia")
            sys.exit(1)

        # Registrar execução
        supabase.table('execucoes_diarias').upsert({
            'data': hoje,
            'quantidade': 1
        }, on_conflict='data').execute()
    ```

- [ ] **Capturar IP de Origem**
  - [ ] Adicionar função:
    ```python
    import requests

    def obter_ip_publico():
        try:
            return requests.get('https://api.ipify.org', timeout=5).text
        except:
            return '0.0.0.0'
    ```
  - [ ] Usar ao registrar envios:
    ```python
    log_data = {
        # ...
        'ip_origem': obter_ip_publico()
    }
    ```

- [ ] **Logs Seguros (Ofuscação)**
  - [ ] Criar função:
    ```python
    def log_seguro(mensagem: str, lead: dict = None):
        if lead:
            lead_id = lead.get('id', 'N/A')[:8]
            tel = lead['telefone']
            tel_ofuscado = tel[:3] + '****' + tel[-4:] if len(tel) > 7 else '****'
            print(f"[LOG] {mensagem} - ID: {lead_id}, Tel: {tel_ofuscado}")
        else:
            print(f"[LOG] {mensagem}")
    ```
  - [ ] Substituir todos `print()` com dados sensíveis

---

## 🟡 DESEJÁVEL (Próximos 90 dias)

### Governança e Documentação

- [ ] **Definir e Nomear DPO**
  - [ ] Escolher responsável (interno ou externo)
  - [ ] Formalizar nomeação (documento assinado)
  - [ ] Publicar contato:
    - [ ] Site: /privacidade
    - [ ] Email: dpo@fullforce.com.br
  - [ ] Treinar DPO sobre ANPD

- [ ] **Publicar Aviso de Privacidade**
  - [ ] Criar página no site: `/privacidade`
  - [ ] Incluir:
    - [ ] Dados coletados
    - [ ] Finalidade do tratamento
    - [ ] Base legal (consentimento)
    - [ ] Direitos dos titulares
    - [ ] Contato do DPO
    - [ ] Procedimento de opt-out
  - [ ] Link em todas as mensagens WhatsApp

- [ ] **Treinar Equipe**
  - [ ] Workshop LGPD (2h) - toda equipe
  - [ ] Tópicos:
    - [ ] Princípios da LGPD
    - [ ] Direitos dos titulares
    - [ ] Procedimentos de atendimento
    - [ ] Escalação de incidentes
  - [ ] Criar manual operacional

- [ ] **Revisar Contratos DPA**
  - [ ] Supabase: Solicitar/assinar DPA
  - [ ] Railway: Solicitar/assinar DPA
  - [ ] WAHA/Meta: Revisar ToS
  - [ ] Incluir cláusulas de:
    - [ ] Transferência internacional de dados
    - [ ] Subprocessadores
    - [ ] Responsabilidade compartilhada

- [ ] **Automatizar Limpeza (Scheduler)**
  - [ ] Opção 1: pg_cron (se disponível no Supabase)
    ```sql
    SELECT cron.schedule(
        'limpeza-lgpd-mensal',
        '0 2 1 * *',
        'SELECT executar_limpeza_completa(false);'
    );
    ```
  - [ ] Opção 2: Railway Cron Job
    - [ ] Criar script: `scripts/cron_limpeza.py`
    - [ ] Configurar no Railway: Cron schedule `0 2 1 * *`
  - [ ] Opção 3: GitHub Actions (workflow)
    ```yaml
    on:
      schedule:
        - cron: '0 2 1 * *'
    jobs:
      limpeza:
        runs-on: ubuntu-latest
        steps:
          - run: python scripts/cron_limpeza.py
    ```

- [ ] **Dashboard de Compliance**
  - [ ] Instalar Metabase ou Grafana
  - [ ] Criar painéis:
    - [ ] Total de leads (ativo/inativo/opt-out)
    - [ ] Envios por dia
    - [ ] Taxa de opt-out
    - [ ] Leads próximos da exclusão
    - [ ] Exportações realizadas (portabilidade)
  - [ ] Configurar alertas:
    - [ ] Email se leads_para_excluir > 100
    - [ ] Notificação se opt-out não processado em 24h

- [ ] **Testes de Segurança**
  - [ ] Criar: `tests/test_security.py`
  - [ ] Testes:
    - [ ] SQL injection protection
    - [ ] Normalização de telefone
    - [ ] RLS habilitado
    - [ ] Credenciais não expostas
  - [ ] Executar: `pytest tests/test_security.py`
  - [ ] Integrar no CI/CD (GitHub Actions)

- [ ] **Backup e Recovery**
  - [ ] Validar backup automático Supabase
  - [ ] Testar restore (mensal):
    ```bash
    # Download backup
    supabase db dump -f backup_$(date +%Y%m%d).sql

    # Testar restore em ambiente de staging
    psql $STAGING_DB < backup_*.sql
    ```
  - [ ] Configurar backup off-site (segunda região)

---

## 📊 Métricas de Acompanhamento

### Segurança

- [ ] Credenciais expostas: **0** ✅
- [ ] Vulnerabilidades críticas: **0** ✅
- [ ] RLS habilitado: **Sim** ✅
- [ ] Testes de segurança: **Passing** ✅

### LGPD

- [ ] Opt-out respondido em: **< 24h** ✅
- [ ] Portabilidade atendida em: **< 15 dias** ✅
- [ ] Leads com data_exclusao vencida: **0** ✅
- [ ] Logs de auditoria retidos: **180 dias** ✅
- [ ] DPO designado: **Sim** ✅

### Processos

- [ ] Limpeza automática: **Mensal** ✅
- [ ] Webhook opt-out: **Funcionando** ✅
- [ ] Sanitização completa: **Implementada** ✅
- [ ] Rate limiting: **Ativo** ✅

---

## 🔍 Validações Diárias

Execute este checklist diariamente:

```bash
# 1. Verificar credenciais seguras
git ls-files | grep -E "\.env$"  # Deve retornar vazio

# 2. Verificar RLS
psql $DB -c "SELECT tablename, rowsecurity FROM pg_tables WHERE tablename='leads';"
# Deve mostrar: rowsecurity = t

# 3. Verificar leads para exclusão
psql $DB -c "SELECT COUNT(*) FROM lgpd_leads_para_exclusao;"
# Se > 50, executar limpeza

# 4. Verificar envios hoje
psql $DB -c "SELECT COUNT(*) FROM whatsapp_envios WHERE DATE(enviado_em) = CURRENT_DATE;"
# Deve estar dentro do LIMITE_DIARIO

# 5. Validar sistema
python scripts/validar_sistema.py
# Todos os checks devem passar
```

---

## 📁 Arquivos de Referência

| Arquivo | Descrição |
|---------|-----------|
| `AUDITORIA_SEGURANCA_LGPD.md` | Relatório completo (25KB) |
| `RESUMO_AUDITORIA.md` | Sumário executivo |
| `docs/LGPD_COMPLIANCE.md` | Documentação de compliance (20KB) |
| `supabase/lgpd_compliance.sql` | Funções LGPD (17KB) |
| `supabase/data_retention.sql` | Retenção automática (16KB) |
| `scripts/processar_opt_out.py` | Script de opt-out (9.4KB) |
| `scripts/exportar_dados_lead.py` | Script de portabilidade (7.9KB) |

---

## ✅ Status de Conformidade

### Atual
- 🔴 Segurança: **62%** (vulnerabilidades críticas)
- 🟢 LGPD: **83%** (base sólida)
- 🟡 Processos: **71%** (automação parcial)

### Meta (após correções)
- 🟢 Segurança: **95%**
- 🟢 LGPD: **98%**
- 🟢 Processos: **95%**

---

## 🚀 Próximos Passos

1. ✅ **HOJE:** Revogar credenciais expostas
2. ✅ **AMANHÃ:** Corrigir SQL injection
3. ✅ **ESTA SEMANA:** Habilitar RLS + remover hardcoded
4. 📅 **PRÓXIMA SEMANA:** Implementar webhook opt-out
5. 📅 **ESTE MÊS:** Sanitização + rate limiting + IP tracking
6. 📅 **PRÓXIMOS 3 MESES:** DPO + treinamento + contratos

---

**Última atualização:** 05/10/2025
**Próxima revisão:** 12/10/2025 (semanal até todas as críticas resolvidas)
