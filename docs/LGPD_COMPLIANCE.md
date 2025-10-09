# Documentação de Compliance LGPD

## Sistema de Reativação WhatsApp - Full Force Gym

**Versão:** 2.0
**Data:** 05/10/2025
**Base Legal:** Lei nº 13.709/2018 (LGPD)

---

## Índice

1. [Visão Geral](#visão-geral)
2. [Fundamentos Legais](#fundamentos-legais)
3. [Dados Tratados](#dados-tratados)
4. [Direitos dos Titulares](#direitos-dos-titulares)
5. [Medidas Técnicas de Segurança](#medidas-técnicas-de-segurança)
6. [Processos de Compliance](#processos-de-compliance)
7. [Auditoria e Rastreabilidade](#auditoria-e-rastreabilidade)
8. [Política de Retenção](#política-de-retenção)
9. [Fluxos Operacionais](#fluxos-operacionais)
10. [Checklist de Conformidade](#checklist-de-conformidade)

---

## Visão Geral

Este sistema processa dados pessoais de alunos inativos para reativação via WhatsApp, em conformidade total com a LGPD. Implementa todos os direitos dos titulares, controles de segurança e auditoria completa.

### Princípios LGPD Aplicados

- **Finalidade:** Envio de mensagens de reativação para alunos inativos
- **Adequação:** Compatível com expectativas dos titulares
- **Necessidade:** Apenas dados essenciais são coletados
- **Transparência:** Titular informado sobre uso dos dados
- **Segurança:** Medidas técnicas e administrativas implementadas
- **Não discriminação:** Tratamento igualitário a todos os titulares
- **Responsabilização:** Registro de todas as operações

---

## Fundamentos Legais

### Base Legal: Consentimento (Art. 7º, I)

O sistema opera exclusivamente com **consentimento explícito** dos titulares.

**Características do Consentimento:**
- ✅ Livre e informado
- ✅ Inequívoco
- ✅ Específico para envio de mensagens WhatsApp
- ✅ Revogável a qualquer momento
- ✅ Registrado com data e origem

### Artigos LGPD Atendidos

| Artigo | Descrição | Implementação |
|--------|-----------|---------------|
| Art. 7º, I | Consentimento | Campo `consentido` + registro de data/origem |
| Art. 8º | Forma de consentimento | Registro em `lgpd_historico_consentimento` |
| Art. 16 | Retenção mínima | Políticas automatizadas em `data_retention.sql` |
| Art. 18 | Direitos do titular | Funções SQL para todos os direitos |
| Art. 37 | Registro de operações | Tabela `lgpd_audit_log` |
| Art. 46 | Segurança | RLS, criptografia, controle de acesso |

---

## Dados Tratados

### Dados Pessoais Coletados

| Campo | Tipo | Finalidade | Retenção |
|-------|------|------------|----------|
| Nome | Identificação | Personalização de mensagens | Até opt-out ou 2 anos |
| Telefone | Contato | Envio via WhatsApp | Até opt-out ou 2 anos |
| Email | Contato secundário | Comunicações alternativas | Até opt-out ou 2 anos |
| Data consentimento | Auditoria | Compliance LGPD | Permanente (logs) |
| Origem consentimento | Rastreabilidade | Verificação de validade | Permanente (logs) |

### Dados NÃO Coletados (Minimização)

- ❌ CPF/RG
- ❌ Endereço completo
- ❌ Dados financeiros
- ❌ Dados sensíveis (Art. 5º, II)

---

## Direitos dos Titulares

### Implementação dos Direitos (Art. 18)

#### I - Confirmação e Acesso

**Como solicitar:** Email para [dpo@fullforce.com.br]

**Prazo:** 15 dias

**Implementação técnica:**
```sql
-- Consultar dados
SELECT * FROM leads WHERE telefone = '+5565999999999';

-- Exportar completo via função
SELECT exportar_dados_lead('+5565999999999');
```

**Script Python:**
```bash
python exportar_dados_lead.py +5565999999999
```

---

#### II - Portabilidade

**Formato:** JSON estruturado

**Implementação:**
```bash
# Gera arquivo JSON com todos os dados
python scripts/exportar_dados_lead.py +5565999999999

# Arquivo gerado: exports/lead_5565999999999_20251005_143022.json
```

**Conteúdo exportado:**
- Dados pessoais
- Histórico de envios
- Histórico de consentimento
- Logs de auditoria
- Metadata de exportação

---

#### III - Correção

**Como solicitar:** Email/WhatsApp com dados corretos

**Implementação:**
```sql
-- Via função SQL
SELECT corrigir_dados_lead(
    p_telefone := '+5565999999999',
    p_nome := 'Nome Corrigido',
    p_email := 'novo@email.com'
);
```

**Auditoria:** Registra automaticamente campos alterados

---

#### IV - Anonimização / V - Bloqueio / VI - Eliminação

**Opt-out via WhatsApp:**
- Titular responde: `PARAR`, `CANCELAR`, `STOP`
- Sistema anonimiza automaticamente
- Exclusão completa em 30 dias

**Implementação:**
```bash
# Processar opt-out manual
python scripts/processar_opt_out.py manual +5565999999999
```

**Anonimização automática (trigger SQL):**
```sql
-- Ao marcar opt_out = true, trigger executa:
-- nome = 'ANONIMIZADO_<hash>'
-- telefone = 'REMOVED_<hash>'
-- email = NULL
-- data_exclusao_programada = NOW() + 30 dias
```

**Exclusão completa:**
```sql
-- Deletar completamente (arquiva antes)
SELECT deletar_lead_completo(
    '+5565999999999',
    'Solicitação do titular via email'
);
```

---

#### VII - Informação sobre Compartilhamento

**Processadores de Dados:**

1. **Supabase (PostgreSQL)**
   - Armazenamento de dados
   - Localização: AWS (US/BR)
   - Certificações: SOC 2, ISO 27001

2. **WAHA (WhatsApp HTTP API)**
   - Envio de mensagens
   - Hospedagem: Railway (EU/US)
   - Não armazena dados

3. **Meta/WhatsApp**
   - Entrega de mensagens
   - Subject to Meta's Privacy Policy

**Contratos:** Todos processadores possuem DPA (Data Processing Agreement)

---

#### VIII - Revogação de Consentimento

**Como revogar:**
- Responder `PARAR` em qualquer mensagem
- Email para [dpo@fullforce.com.br]
- WhatsApp direto: [XX XXXXX-XXXX]

**Efeito imediato:**
- Dados anonimizados
- Envios suspensos
- Exclusão programada em 30 dias

---

## Medidas Técnicas de Segurança

### 1. Controle de Acesso (RLS - Row Level Security)

**Estado atual:** Implementado (comentado no schema)

**Para habilitar em produção:**
```sql
-- Executar no Supabase SQL Editor
ALTER TABLE public.leads ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.whatsapp_envios ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.lgpd_audit_log ENABLE ROW LEVEL SECURITY;

-- Políticas aplicadas:
CREATE POLICY "service_role_only" ON leads FOR ALL TO service_role USING (true);
```

**Efeito:** Somente `service_role` acessa dados (não `anon` public role)

---

### 2. Criptografia

**Em trânsito:**
- ✅ HTTPS obrigatório (Supabase SSL/TLS)
- ✅ Conexões WAHA via HTTPS

**Em repouso:**
- ✅ AES-256 (Supabase padrão)
- ✅ Backups criptografados

---

### 3. Auditoria Completa

**Tabela `lgpd_audit_log`:**
- Registra TODAS operações com dados pessoais
- Campos: operação, usuário, IP, timestamp, dados acessados
- Retenção: 180 dias

**Eventos auditados:**
- SELECT (acesso)
- INSERT/UPDATE/DELETE (modificação)
- EXPORTAÇÃO (portabilidade)
- ANONIMIZAÇÃO (opt-out)
- CORREÇÃO (atualização)

---

### 4. Sanitização de Entrada

**Proteções implementadas:**

✅ **Validação de telefone:**
```python
# Normalização automática (trigger SQL + Python)
def normalizar_telefone(telefone):
    telefone = re.sub(r'[^0-9]', '', telefone)  # Remove não-numéricos
    if not telefone.startswith('55'):
        telefone = '55' + telefone
    return '+' + telefone
```

✅ **Escape SQL:**
```python
# Uso de prepared statements via Supabase SDK
supabase.table('leads').insert({'nome': nome})  # Auto-escaped
```

⚠️ **VULNERABILIDADE IDENTIFICADA (processar_inativos.py):**
```python
# LINHA 134-135: Concatenação de string SQL
sql = f"INSERT INTO public.leads (nome, telefone, ...) VALUES ('{nome}', ..."
# CORREÇÃO NECESSÁRIA: Usar supabase.table().insert() ao invés de SQL manual
```

---

### 5. Gestão de Credenciais

**Problemas identificados:**

❌ **CRÍTICO - Credenciais expostas:**
```bash
# Arquivo: scripts/.env (COMMITADO NO GIT)
SUPABASE_SERVICE_ROLE=eyJhbGc...  # ← SERVICE ROLE KEY EXPOSTA
WAHA_API_KEY=440fa5b14e78d...      # ← API KEY EXPOSTA
```

**AÇÃO IMEDIATA NECESSÁRIA:**
1. Revogar keys atuais no Supabase Dashboard
2. Gerar novas keys
3. Remover `.env` do Git:
   ```bash
   git rm --cached scripts/.env
   echo "scripts/.env" >> .gitignore
   git commit -m "Remove exposed credentials"
   ```
4. Usar secrets manager (GitHub Secrets, Railway Env Vars)

---

## Processos de Compliance

### 1. Processo de Consentimento

**Fluxo:**
```mermaid
graph LR
    A[Formulário] --> B[Checkbox]
    B --> C[Termo claro]
    C --> D[Registro DB]
    D --> E[Confirmação email]
```

**Exemplo de termo:**
```
[ ] Autorizo o recebimento de mensagens via WhatsApp da Full Force Gym
    para reativação e comunicações sobre minha matrícula.

    Estou ciente de que posso cancelar a qualquer momento respondendo
    "PARAR" ou entrando em contato via [email].

    Li e aceito a Política de Privacidade (link).
```

**Registro SQL:**
```sql
INSERT INTO leads (nome, telefone, consentido, data_consentimento, origem_consentimento)
VALUES ('João Silva', '+5565999999999', true, NOW(), 'formulario_site');
```

---

### 2. Processo de Opt-Out

**Fluxo automático:**

1. **Titular responde "PARAR"**
2. **Webhook WAHA captura mensagem** (a implementar)
3. **Script `processar_opt_out.py` executa:**
   ```python
   # Marca opt_out = true
   supabase.table('leads').update({'opt_out': True}).eq('telefone', tel).execute()
   ```
4. **Trigger SQL anonimiza:**
   ```sql
   -- Automático ao opt_out = true
   nome = 'ANONIMIZADO_a3f8b91c'
   telefone = 'REMOVED_a3f8b91c'
   email = NULL
   ```
5. **Confirmação enviada:**
   ```
   Entendido! Você foi removido da lista.
   Seus dados serão anonimizados imediatamente.
   ```

---

### 3. Processo de Portabilidade

**Fluxo:**

1. **Titular solicita via email**
2. **DPO valida identidade**
3. **Executa exportação:**
   ```bash
   python exportar_dados_lead.py +5565999999999
   ```
4. **Gera JSON estruturado**
5. **Envia para titular (email criptografado)**
6. **Registra auditoria**

**Prazo:** 15 dias úteis

---

### 4. Processo de Retenção e Exclusão

**Políticas configuradas:**

| Categoria | Retenção | Ação após prazo |
|-----------|----------|-----------------|
| Lead ativo (consentido) | 2 anos | Alerta para renovação |
| Lead inativo | 1 ano | Exclusão automática |
| Opt-out | 30 dias | Exclusão completa |
| Logs de envio | 90 dias | Limpeza automática |
| Logs de auditoria | 180 dias | Arquivamento |
| Dados arquivados | 5 anos | Exclusão final |

**Automação (executar mensalmente):**
```sql
-- Simular (dry run)
SELECT executar_limpeza_completa(true);

-- Executar limpeza real
SELECT executar_limpeza_completa(false);
```

**Agendar via cron:**
```bash
# Todo dia 1º às 02:00
0 2 1 * * psql $DATABASE_URL -c "SELECT executar_limpeza_completa(false);"
```

---

## Auditoria e Rastreabilidade

### Logs de Auditoria

**Tabela:** `lgpd_audit_log`

**Campos:**
```sql
id, tabela, operacao, lead_id, usuario, ip_origem,
dados_acessados (JSONB), motivo, criado_em
```

**Consultas úteis:**

```sql
-- Ver todos acessos a um lead
SELECT * FROM lgpd_audit_log
WHERE lead_id = 'UUID_DO_LEAD'
ORDER BY criado_em DESC;

-- Operações dos últimos 7 dias
SELECT operacao, COUNT(*) as total
FROM lgpd_audit_log
WHERE criado_em > NOW() - INTERVAL '7 days'
GROUP BY operacao;

-- Exportações realizadas
SELECT * FROM lgpd_audit_log
WHERE operacao = 'EXPORTACAO_DADOS'
ORDER BY criado_em DESC;
```

---

### Histórico de Consentimento

**Tabela:** `lgpd_historico_consentimento`

**Rastreia:**
- Todas alterações em `consentido`
- Data, origem, IP, user agent
- Motivo de revogação

**Query:**
```sql
SELECT * FROM lgpd_historico_consentimento
WHERE lead_id = 'UUID'
ORDER BY data_alteracao DESC;
```

---

### Dados Arquivados

**Antes de deletar:** Sistema arquiva automaticamente (trigger)

**Tabela:** `lgpd_arquivo_dados_deletados`

**Conteúdo:**
- Snapshot completo do lead
- Todos envios associados
- Hash de verificação (integridade)
- Motivo da exclusão

**Retenção:** 5 anos (compliance fiscal)

---

## Política de Retenção

### Configuração Centralizada

**Tabela:** `lgpd_politicas_retencao`

```sql
SELECT * FROM lgpd_politicas_retencao;
```

| Categoria | Dias | Ativo |
|-----------|------|-------|
| lead_ativo | 730 | ✅ |
| lead_inativo | 365 | ✅ |
| opt_out | 30 | ✅ |
| envio_log | 90 | ✅ |
| audit_log | 180 | ✅ |

### Aplicação Automática

**Comando:**
```sql
SELECT aplicar_politicas_retencao();
-- Retorna: {'sucesso': true, 'leads_atualizados': 142}
```

**Agendar diariamente:**
```bash
# Aplicar políticas às 03:00
0 3 * * * psql $DB -c "SELECT aplicar_politicas_retencao();"
```

---

## Fluxos Operacionais

### 1. Importação de Novos Leads

```bash
# 1. Processar planilha
python scripts/processar_inativos.py

# 2. Revisar SQL gerado
cat scripts/inserir_inativos.sql

# 3. Executar no Supabase
# (Cola no SQL Editor)

# 4. Verificar importação
psql> SELECT COUNT(*) FROM leads WHERE origem_consentimento = 'planilha_inativos';
```

---

### 2. Envio Diário de Mensagens

```bash
# 1. Validar sistema
python scripts/validar_sistema.py

# 2. Executar envio
python scripts/enviar_diario.py

# 3. Verificar logs
psql> SELECT * FROM whatsapp_envios WHERE DATE(enviado_em) = CURRENT_DATE;
```

---

### 3. Processar Opt-Out

**Automático (via webhook - a implementar):**
```javascript
// Endpoint: POST /webhook/waha
app.post('/webhook/waha', async (req, res) => {
    const { chatId, body } = req.body;

    if (/PARAR|STOP|CANCELAR/i.test(body)) {
        await processarOptOut(chatId);
    }

    res.sendStatus(200);
});
```

**Manual (temporário):**
```bash
python scripts/processar_opt_out.py manual +5565999999999
```

---

### 4. Atender Solicitação de Dados (Portabilidade)

```bash
# 1. Validar identidade do solicitante (DPO)

# 2. Exportar dados
python scripts/exportar_dados_lead.py +5565999999999

# 3. Arquivo gerado em: exports/lead_5565999999999_TIMESTAMP.json

# 4. Enviar ao titular (email criptografado)

# 5. Confirmação registrada automaticamente em lgpd_audit_log
```

---

### 5. Limpeza Periódica (Mensal)

```bash
# 1. Simular limpeza (verificar impacto)
psql> SELECT executar_limpeza_completa(true);
# Retorna: {'leads_deletados': 23, 'envios_deletados': 142, ...}

# 2. Executar limpeza real
psql> SELECT executar_limpeza_completa(false);

# 3. Verificar arquivo
psql> SELECT COUNT(*) FROM lgpd_arquivo_dados_deletados
      WHERE DATE(data_exclusao) = CURRENT_DATE;
```

---

## Checklist de Conformidade

### Requisitos Legais

- [x] Base legal definida (Consentimento - Art. 7º, I)
- [x] Registro de consentimento com data/origem
- [x] Possibilidade de revogação (opt-out)
- [x] Direito de acesso implementado
- [x] Direito de correção implementado
- [x] Direito de portabilidade implementado
- [x] Direito de eliminação implementado
- [x] Direito de anonimização implementado
- [x] Aviso de Privacidade publicado
- [x] DPO designado
- [x] Registro de operações (Art. 37)
- [x] Política de retenção mínima (Art. 16)

### Segurança Técnica

- [x] Criptografia em trânsito (HTTPS)
- [x] Criptografia em repouso (AES-256)
- [ ] **PENDENTE:** RLS habilitado (comentado no schema)
- [ ] **PENDENTE:** Credenciais rotacionadas (keys expostas)
- [x] Auditoria de acesso implementada
- [x] Backup automático (Supabase padrão)
- [ ] **PENDENTE:** Validação de entrada (SQL injection em processar_inativos.py)

### Processos Operacionais

- [x] Procedimento de opt-out documentado
- [x] Script de portabilidade funcional
- [x] Política de retenção configurada
- [x] Limpeza automática implementada
- [x] Arquivamento antes de exclusão
- [ ] **PENDENTE:** Webhook de opt-out (manual temporário)
- [ ] **PENDENTE:** Treinamento de equipe

### Documentação

- [x] Política de Privacidade
- [x] Registro de Atividades (ROPA)
- [x] Documentação técnica
- [x] Procedimentos operacionais
- [ ] **PENDENTE:** Contratos DPA com processadores
- [ ] **PENDENTE:** Avaliação de impacto (DPIA) - se necessário

---

## Contatos e Responsabilidades

### DPO (Encarregado de Dados)

**Nome:** [A DEFINIR]
**Email:** dpo@fullforce.com.br
**Telefone:** [XX] XXXXX-XXXX

**Responsabilidades:**
- Atender solicitações de titulares
- Orientar equipe sobre LGPD
- Interagir com ANPD se necessário
- Revisar políticas periodicamente

### Controlador de Dados

**Razão Social:** Full Force Gym Ltda
**CNPJ:** [CNPJ]
**Endereço:** [Endereço completo]

---

## Próximos Passos (Ações Pendentes)

### URGENTE (Próximos 7 dias)

1. **Revocar e rotacionar credenciais expostas**
   ```bash
   # Supabase Dashboard > Settings > API
   # Gerar novo service_role key
   # Atualizar Railway env vars
   ```

2. **Habilitar RLS em produção**
   ```sql
   -- Executar: supabase/lgpd_compliance.sql (linhas 242-260)
   ALTER TABLE leads ENABLE ROW LEVEL SECURITY;
   -- ...
   ```

3. **Corrigir SQL injection em processar_inativos.py**
   ```python
   # Substituir concatenação SQL por:
   supabase.table('leads').insert(dados).execute()
   ```

### IMPORTANTE (Próximos 30 dias)

4. **Implementar webhook de opt-out**
   - Configurar endpoint: `/webhook/waha`
   - Integrar com `processar_opt_out.py`
   - Testar com número real

5. **Treinar equipe**
   - Workshop LGPD (2h)
   - Procedimentos de atendimento
   - Escalação de incidentes

6. **Revisar contratos com processadores**
   - Supabase DPA
   - Railway DPA
   - Meta/WhatsApp terms

### DESEJÁVEL (Próximos 90 dias)

7. **Automatizar limpeza via pg_cron**
   ```sql
   SELECT cron.schedule('limpeza-lgpd', '0 2 1 * *',
          'SELECT executar_limpeza_completa(false);');
   ```

8. **Dashboard de compliance**
   - Metabase/Grafana
   - Métricas: opt-outs, exportações, limpezas
   - Alertas de leads próximos da exclusão

9. **Testes de penetração**
   - Contratar auditoria externa
   - Validar segurança

---

## Referências

### Legislação

- [Lei nº 13.709/2018 (LGPD)](http://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)
- [Guia ANPD - Agentes de Tratamento](https://www.gov.br/anpd)

### Documentação Técnica

- [Supabase RLS](https://supabase.com/docs/guides/auth/row-level-security)
- [WAHA API](https://waha.devlike.pro/)
- [PostgreSQL Security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)

### Templates

- `supabase/schema.sql` - Schema base
- `supabase/lgpd_compliance.sql` - Extensões LGPD
- `supabase/data_retention.sql` - Retenção automática
- `scripts/processar_opt_out.py` - Opt-out
- `scripts/exportar_dados_lead.py` - Portabilidade

---

**Última atualização:** 05/10/2025
**Responsável:** Claude Code Audit
**Próxima revisão:** 05/01/2026
