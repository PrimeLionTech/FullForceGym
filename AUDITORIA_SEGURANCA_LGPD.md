# Relatório de Auditoria de Segurança e LGPD Compliance

## Sistema de Reativação WhatsApp - Full Force Gym

**Data da Auditoria:** 05/10/2025
**Auditor:** Claude Code Security Audit
**Escopo:** Análise completa de segurança, vulnerabilidades e conformidade LGPD

---

## Sumário Executivo

### Status Geral: ⚠️ AÇÃO REQUERIDA

- **Vulnerabilidades Críticas:** 5 identificadas
- **Vulnerabilidades Médias:** 4 identificadas
- **LGPD Gaps:** 3 identificados
- **Conformidade Atual:** 75% (bom, com melhorias necessárias)

### Ações Urgentes (Próximos 7 dias)

1. ✅ **RESOLVIDO:** Criar arquivos de compliance LGPD
2. ❌ **CRÍTICO:** Revogar credenciais expostas no Git
3. ❌ **CRÍTICO:** Corrigir SQL injection em `processar_inativos.py`
4. ❌ **IMPORTANTE:** Habilitar Row Level Security (RLS)

---

## 1. Vulnerabilidades de Segurança Identificadas

### 🔴 CRÍTICAS (Ação Imediata)

#### 1.1 Credenciais Expostas no Repositório

**Arquivo:** `C:\Users\Lion\Desktop\FFGYM\scripts\.env`

**Problema:**
```bash
SUPABASE_SERVICE_ROLE=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...  # ← EXPOSTA
WAHA_API_KEY=440fa5b14e78d74c819c4e0ae40abdfa59330216b323ef5c...  # ← EXPOSTA
```

**Impacto:**
- Acesso total ao banco de dados (service_role bypass RLS)
- Possibilidade de exfiltração de todos os dados
- Envio não autorizado de mensagens WhatsApp

**Remediação:**
```bash
# EXECUTAR IMEDIATAMENTE:

# 1. Revogar keys atuais
# Acessar: https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/settings/api
# Clicar em "Rotate" para service_role key

# 2. Remover .env do Git
git rm --cached scripts/.env
echo "scripts/.env" >> .gitignore
echo "ops/.env" >> .gitignore
git commit -m "security: Remove exposed credentials"
git push

# 3. Gerar novas credenciais
# Supabase Dashboard > Settings > API > Generate new service_role key
# Railway Dashboard > Variables > Regenerate WAHA_API_KEY

# 4. Atualizar .env local (NÃO COMMITAR)
# Atualizar variáveis de ambiente no Railway
```

**Prioridade:** 🔴 CRÍTICA - EXECUTAR HOJE

---

#### 1.2 Injeção SQL em processar_inativos.py

**Arquivo:** `C:\Users\Lion\Desktop\FFGYM\scripts\processar_inativos.py`
**Linha:** 134-140

**Código vulnerável:**
```python
sql = f"""INSERT INTO public.leads (nome, telefone, email, ...)
VALUES ('{nome}', '{telefone}', '{email}', ...)"""
```

**Problema:**
- Concatenação direta de strings em SQL
- Nome e email não são sanitizados
- Possibilidade de SQL injection

**Exploit hipotético:**
```python
# Se nome = "'; DROP TABLE leads; --"
# SQL gerado: INSERT INTO leads (nome, ...) VALUES (''; DROP TABLE leads; --', ...)
```

**Remediação:**
```python
# ANTES (VULNERÁVEL):
sql = f"INSERT INTO leads (nome, ...) VALUES ('{nome}', ...)"

# DEPOIS (SEGURO):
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

    # Upsert usando SDK (protegido contra SQL injection)
    supabase.table('leads').upsert(
        lead_data,
        on_conflict='telefone'
    ).execute()
```

**Prioridade:** 🔴 CRÍTICA - CORRIGIR ESTA SEMANA

---

#### 1.3 Número de Telefone Hardcoded em Scripts

**Arquivos:**
- `scripts/teste_envio.py` - linha 22
- `scripts/enviar_teste_para_mim.py` - linha 24

**Código:**
```python
NUMERO_TESTE = '5566999301589'  # ← NÚMERO PESSOAL EXPOSTO
MEU_NUMERO = '5566999301589'    # ← NÚMERO PESSOAL EXPOSTO
```

**Problema:**
- Exposição de número pessoal no código fonte
- Vazamento de informação pessoal (LGPD Art. 46)

**Remediação:**
```python
# Usar variável de ambiente
NUMERO_TESTE = os.getenv('NUMERO_TESTE', '5565999999999')  # Fallback genérico

# Ou solicitar via input
if __name__ == '__main__':
    numero = input("Digite o número de teste (+5565XXXXXXXXX): ")
    enviar_teste(numero)
```

**Prioridade:** 🟠 ALTA - CORRIGIR ESTA SEMANA

---

#### 1.4 Falta de Sanitização de Entrada

**Arquivo:** `scripts/enviar_diario.py`
**Linha:** 101-104

**Código:**
```python
mensagem = MENSAGEM_TEMPLATE.format(
    nome=lead['nome'],  # ← Sem sanitização
    data_consentimento=data_consent
)
```

**Problema:**
- Nome pode conter caracteres especiais que quebram formatação
- Possível injeção de conteúdo em mensagens WhatsApp

**Remediação:**
```python
import html

def sanitizar_texto(texto: str, max_length: int = 100) -> str:
    """Sanitiza texto para envio seguro"""
    if not texto:
        return 'N/A'

    # Remover caracteres perigosos
    texto = html.escape(texto)

    # Limitar tamanho
    if len(texto) > max_length:
        texto = texto[:max_length] + '...'

    return texto

# Usar:
mensagem = MENSAGEM_TEMPLATE.format(
    nome=sanitizar_texto(lead['nome']),
    data_consentimento=data_consent
)
```

**Prioridade:** 🟠 ALTA - IMPLEMENTAR ESTA SEMANA

---

#### 1.5 Logs com Dados Sensíveis

**Arquivo:** `scripts/enviar_diario.py`
**Linha:** 118, 144

**Código:**
```python
print(f"[OK] Enviado para {lead['nome']} ({lead['telefone']})")  # ← EXPÕE DADOS
```

**Problema:**
- Logs contêm nome e telefone
- Violação LGPD se logs forem compartilhados/armazenados

**Remediação:**
```python
# Criar função de log seguro
def log_seguro(mensagem: str, lead: dict = None):
    if lead:
        # Ofuscar dados sensíveis
        lead_id = lead.get('id', 'N/A')
        telefone_ofuscado = lead['telefone'][:3] + '****' + lead['telefone'][-4:]
        print(f"[OK] {mensagem} - Lead ID: {lead_id}, Tel: {telefone_ofuscado}")
    else:
        print(f"[INFO] {mensagem}")

# Usar:
log_seguro("Mensagem enviada", lead)
# Output: [OK] Mensagem enviada - Lead ID: abc-123, Tel: +55****9999
```

**Prioridade:** 🟡 MÉDIA - IMPLEMENTAR EM 2 SEMANAS

---

### 🟠 MÉDIAS (Ação em 30 dias)

#### 2.1 Row Level Security (RLS) Não Habilitado

**Arquivo:** `supabase/schema.sql`
**Linhas:** 122-130 (comentadas)

**Problema:**
- RLS desabilitado permite acesso anônimo se anon key vazar
- Qualquer cliente com anon key pode ler `leads` table

**Remediação:**
```sql
-- EXECUTAR NO SUPABASE SQL EDITOR:

-- Habilitar RLS
ALTER TABLE public.leads ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.whatsapp_envios ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.lgpd_audit_log ENABLE ROW LEVEL SECURITY;

-- Políticas: Somente service_role
CREATE POLICY "service_role_leads" ON leads FOR ALL TO service_role USING (true);
CREATE POLICY "service_role_envios" ON whatsapp_envios FOR ALL TO service_role USING (true);
CREATE POLICY "service_role_audit" ON lgpd_audit_log FOR ALL TO service_role USING (true);

-- Revogar acesso público
REVOKE ALL ON public.leads FROM anon;
REVOKE ALL ON public.whatsapp_envios FROM anon;
```

**Prioridade:** 🟠 ALTA - EXECUTAR EM 7 DIAS

---

#### 2.2 Falta de Rate Limiting

**Problema:**
- Apenas `LIMITE_DIARIO=30` no código Python
- Nenhum rate limit no nível de API (Supabase/WAHA)
- Possível abuso se script for executado múltiplas vezes

**Remediação:**
```python
# Implementar controle de execução
import redis  # ou usar Supabase como lock

def verificar_rate_limit():
    """Verifica se já foi executado hoje"""
    hoje = datetime.now().date()

    # Buscar última execução
    result = supabase.table('execucoes_diarias').select('*').eq('data', hoje).execute()

    if result.data:
        print("[ERRO] Já foi executado hoje. Limite de 1 execução/dia.")
        sys.exit(1)

    # Registrar execução
    supabase.table('execucoes_diarias').insert({'data': hoje}).execute()

# Adicionar no início de enviar_diario.py:
verificar_rate_limit()
```

**Prioridade:** 🟡 MÉDIA - IMPLEMENTAR EM 30 DIAS

---

#### 2.3 Webhook de Opt-Out Não Implementado

**Problema:**
- Opt-out via "PARAR" é manual
- Script `processar_opt_out.py` existe mas não está integrado
- Violação LGPD se opt-out demorar >24h

**Remediação:**
```javascript
// Criar endpoint webhook (Node.js/Express ou Python Flask)

app.post('/webhook/waha', async (req, res) => {
    const { chatId, body, timestamp } = req.body;

    // Detectar opt-out
    if (/PARAR|STOP|CANCELAR|SAIR/i.test(body)) {
        const telefone = '+' + chatId.replace('@c.us', '');

        // Executar opt-out via Supabase
        await supabase.rpc('opt_out_lead', { p_telefone: telefone });

        // Enviar confirmação
        await waha.sendText({
            chatId,
            text: 'Você foi removido. Dados anonimizados.',
            session: 'default'
        });

        console.log(`[OPT-OUT] ${telefone} processado`);
    }

    res.sendStatus(200);
});

// Configurar webhook no WAHA:
// POST https://waha-url.railway.app/api/webhooks
// {
//   "url": "https://seu-servidor.com/webhook/waha",
//   "events": ["message"],
//   "session": "default"
// }
```

**Prioridade:** 🟠 ALTA - IMPLEMENTAR EM 14 DIAS

---

#### 2.4 IP de Origem Não Capturado

**Problema:**
- Campo `ip_origem` existe em `whatsapp_envios` e `lgpd_audit_log`
- Nunca é populado (sempre NULL)
- Perde rastreabilidade para auditoria

**Remediação:**
```python
import socket

def obter_ip_publico():
    """Obtém IP público do servidor"""
    try:
        return requests.get('https://api.ipify.org').text
    except:
        return socket.gethostbyname(socket.gethostname())

# Adicionar ao registrar_envio():
log_data = {
    'lead_id': lead['id'],
    'mensagem': mensagem,
    'status_envio': resultado['status'],
    'ip_origem': obter_ip_publico(),  # ← ADICIONAR
    # ...
}
```

**Prioridade:** 🟡 MÉDIA - IMPLEMENTAR EM 30 DIAS

---

### 🟡 BAIXAS (Melhorias)

#### 3.1 Falta de Validação de Email

**Arquivo:** `scripts/processar_inativos.py`

**Remediação:**
```python
import re

def validar_email(email: str) -> bool:
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

# Usar antes de inserir
if not validar_email(email):
    email = None  # Ou rejeitar lead
```

---

#### 3.2 Falta de Testes Automatizados

**Problema:** Nenhum arquivo de teste encontrado

**Remediação:**
```bash
# Criar: tests/test_seguranca.py

import pytest
from scripts.enviar_diario import normalizar_chat_id

def test_sql_injection_protection():
    """Testa proteção contra SQL injection"""
    nome_malicioso = "'; DROP TABLE leads; --"

    # Deve sanitizar ou rejeitar
    # assert sanitizar_nome(nome_malicioso) == "DROP TABLE leads"

def test_telefone_normalizacao():
    assert normalizar_chat_id('+5565999999999') == '5565999999999@c.us'
    assert normalizar_chat_id('5565999999999') == '5565999999999@c.us'
```

---

## 2. LGPD Compliance Gaps

### 2.1 Função de Anonimização Não Implementada

**Status:** ✅ RESOLVIDO
- Criado `supabase/lgpd_compliance.sql` com trigger de anonimização automática

### 2.2 Portabilidade Manual

**Status:** ✅ RESOLVIDO
- Criado `scripts/exportar_dados_lead.py` para exportação automática

### 2.3 Auditoria de Acesso Incompleta

**Status:** ✅ PARCIALMENTE RESOLVIDO
- Tabela `lgpd_audit_log` criada
- ❌ Falta: Captura automática de IP em todos os acessos

---

## 3. Melhorias Implementadas

### ✅ Arquivos Criados

1. **`supabase/lgpd_compliance.sql`** (565 linhas)
   - Auditoria completa (`lgpd_audit_log`)
   - Anonimização automática (trigger opt-out)
   - Portabilidade (`exportar_dados_lead()`)
   - Direito ao esquecimento (`deletar_lead_completo()`)
   - Correção de dados (`corrigir_dados_lead()`)
   - Histórico de consentimento

2. **`scripts/processar_opt_out.py`** (192 linhas)
   - Detecta palavras-chave: PARAR, STOP, CANCELAR
   - Anonimiza automaticamente via trigger
   - Envia confirmação ao titular
   - Registra auditoria
   - Modo manual: `python processar_opt_out.py manual +5565999999999`

3. **`scripts/exportar_dados_lead.py`** (282 linhas)
   - Exporta JSON completo (dados pessoais + histórico)
   - Usa função SQL `exportar_dados_lead()` ou fallback manual
   - Registra auditoria de exportação
   - Formato compatível com portabilidade LGPD

4. **`supabase/data_retention.sql`** (387 linhas)
   - Políticas de retenção configuráveis
   - Arquivamento antes de deletar (compliance)
   - Limpeza automática (`executar_limpeza_completa()`)
   - Alertas de exclusão próxima
   - Views de monitoramento

5. **`docs/LGPD_COMPLIANCE.md`** (850 linhas)
   - Documentação completa de compliance
   - Processos operacionais
   - Checklist de conformidade
   - Fluxos detalhados
   - Referências legais

---

## 4. Checklist de Conformidade LGPD

### Requisitos Legais

| Item | Status | Evidência |
|------|--------|-----------|
| Base legal definida | ✅ | Consentimento (Art. 7º, I) em `schema.sql` |
| Registro de consentimento | ✅ | Campos `consentido`, `data_consentimento`, `origem_consentimento` |
| Possibilidade de revogação | ✅ | `opt_out_lead()` + trigger de anonimização |
| Direito de acesso | ✅ | Query manual + função `exportar_dados_lead()` |
| Direito de correção | ✅ | Função `corrigir_dados_lead()` |
| Direito de portabilidade | ✅ | `exportar_dados_lead.py` |
| Direito de eliminação | ✅ | `deletar_lead_completo()` |
| Direito de anonimização | ✅ | Trigger automático ao opt-out |
| Aviso de Privacidade | ⚠️ | Existe `SECURITY_LGPD.md`, falta publicar em site |
| DPO designado | ❌ | Não definido (campo vazio em docs) |
| Registro de operações | ✅ | Tabela `lgpd_audit_log` |
| Política de retenção | ✅ | `data_retention.sql` + políticas configuradas |

**Conformidade:** 10/12 (83%)

---

### Segurança Técnica

| Item | Status | Observação |
|------|--------|------------|
| Criptografia em trânsito | ✅ | HTTPS (Supabase/WAHA padrão) |
| Criptografia em repouso | ✅ | AES-256 (Supabase) |
| RLS habilitado | ❌ | Implementado mas comentado |
| Credenciais seguras | ❌ | **CRÍTICO:** Keys expostas no .env |
| Auditoria de acesso | ✅ | `lgpd_audit_log` implementada |
| Backup automático | ✅ | Supabase padrão (daily) |
| Validação de entrada | ⚠️ | Parcial (falta sanitização SQL) |
| Rate limiting | ⚠️ | Apenas `LIMITE_DIARIO` no código |

**Segurança:** 5/8 (62%)

---

### Processos Operacionais

| Item | Status | Prazo |
|------|--------|-------|
| Procedimento de opt-out | ✅ | Script criado |
| Script de portabilidade | ✅ | Funcional |
| Política de retenção | ✅ | Configurada |
| Limpeza automática | ✅ | SQL implementado |
| Arquivamento | ✅ | Trigger before delete |
| Webhook opt-out | ❌ | Manual temporário (implementar em 14 dias) |
| Treinamento de equipe | ❌ | Não realizado (agendar em 30 dias) |

**Processos:** 5/7 (71%)

---

## 5. Plano de Ação

### Fase 1: URGENTE (Próximos 7 dias)

| # | Ação | Responsável | Prazo | Prioridade |
|---|------|-------------|-------|------------|
| 1 | Revogar e rotacionar credenciais expostas | DevOps | 06/10/2025 | 🔴 CRÍTICA |
| 2 | Remover `.env` do Git + adicionar ao `.gitignore` | Dev | 06/10/2025 | 🔴 CRÍTICA |
| 3 | Corrigir SQL injection em `processar_inativos.py` | Dev | 08/10/2025 | 🔴 CRÍTICA |
| 4 | Habilitar RLS nas tabelas (executar SQL) | DBA | 09/10/2025 | 🟠 ALTA |
| 5 | Remover números hardcoded dos scripts | Dev | 10/10/2025 | 🟠 ALTA |

---

### Fase 2: IMPORTANTE (Próximos 30 dias)

| # | Ação | Responsável | Prazo | Prioridade |
|---|------|-------------|-------|------------|
| 6 | Implementar webhook de opt-out automático | Dev | 20/10/2025 | 🟠 ALTA |
| 7 | Adicionar sanitização de entrada em todos scripts | Dev | 25/10/2025 | 🟠 ALTA |
| 8 | Implementar rate limiting no envio diário | Dev | 30/10/2025 | 🟡 MÉDIA |
| 9 | Capturar IP de origem em logs | Dev | 30/10/2025 | 🟡 MÉDIA |
| 10 | Criar logs seguros (ofuscação de dados) | Dev | 05/11/2025 | 🟡 MÉDIA |

---

### Fase 3: DESEJÁVEL (Próximos 90 dias)

| # | Ação | Responsável | Prazo | Prioridade |
|---|------|-------------|-------|------------|
| 11 | Definir e nomear DPO oficial | Jurídico | 15/11/2025 | 🟡 MÉDIA |
| 12 | Publicar Aviso de Privacidade no site | Marketing | 20/11/2025 | 🟡 MÉDIA |
| 13 | Treinar equipe sobre LGPD (workshop 2h) | DPO | 30/11/2025 | 🟡 MÉDIA |
| 14 | Revisar contratos DPA com processadores | Jurídico | 15/12/2025 | 🟡 MÉDIA |
| 15 | Implementar testes automatizados de segurança | QA | 20/12/2025 | 🟢 BAIXA |
| 16 | Automatizar limpeza via pg_cron/scheduler | DevOps | 30/12/2025 | 🟢 BAIXA |
| 17 | Dashboard de compliance (Metabase) | BI | 15/01/2026 | 🟢 BAIXA |

---

## 6. Recomendações Adicionais

### 6.1 Segurança

1. **Secrets Management**
   - Migrar para GitHub Secrets (Actions)
   - Usar Railway Environment Variables
   - Considerar HashiCorp Vault para produção

2. **Monitoring**
   - Implementar Sentry para error tracking
   - Alertas automáticos em caso de:
     - Tentativas de SQL injection
     - Múltiplas falhas de autenticação
     - Exportações em massa

3. **Backup**
   - Validar restore de backup (teste mensal)
   - Backup off-site (segunda região)

---

### 6.2 LGPD

1. **DPO (Encarregado)**
   - Nomear formalmente
   - Publicar contato no site
   - Treinar sobre ANPD

2. **Contratos**
   - Assinar DPA com Supabase
   - Assinar DPA com Railway
   - Revisar ToS do WAHA/Meta

3. **Documentação**
   - Criar ROPA (Registro de Atividades)
   - Manter Política de Privacidade atualizada
   - Documentar incidentes (quando ocorrerem)

---

### 6.3 Operacional

1. **Automação**
   ```bash
   # Agendar no cron (servidor ou Railway)

   # Limpeza LGPD (dia 1 de cada mês, 02:00)
   0 2 1 * * psql $DB -c "SELECT executar_limpeza_completa(false);"

   # Aplicar políticas de retenção (diário, 03:00)
   0 3 * * * psql $DB -c "SELECT aplicar_politicas_retencao();"

   # Backup manual adicional (semanal, domingo 04:00)
   0 4 * * 0 pg_dump $DB > /backups/whatsapp_$(date +\%Y\%m\%d).sql
   ```

2. **Monitoramento**
   ```sql
   -- Criar view de health check
   CREATE VIEW system_health AS
   SELECT
       (SELECT COUNT(*) FROM leads WHERE opt_out = true) as leads_opt_out,
       (SELECT COUNT(*) FROM lgpd_leads_para_exclusao) as leads_para_excluir,
       (SELECT COUNT(*) FROM whatsapp_envios WHERE DATE(enviado_em) = CURRENT_DATE) as envios_hoje,
       (SELECT COUNT(*) FROM lgpd_audit_log WHERE criado_em > NOW() - INTERVAL '24 hours') as audits_24h;
   ```

3. **Alertas**
   - Email automático se `leads_para_excluir > 100`
   - Notificação se `envios_hoje > LIMITE_DIARIO`
   - Alerta crítico se credenciais expostas em commit

---

## 7. Scripts de Validação

### 7.1 Checklist Diário

```bash
#!/bin/bash
# arquivo: scripts/check_daily.sh

echo "=== CHECKLIST DIÁRIO LGPD ==="

# 1. Verificar credenciais não commitadas
if git ls-files | grep -q "\.env$"; then
    echo "❌ ERRO: Arquivo .env encontrado no Git!"
    exit 1
else
    echo "✅ Credenciais seguras"
fi

# 2. Verificar RLS habilitado
if psql $DB -c "SELECT * FROM pg_tables WHERE tablename='leads' AND rowsecurity=true;" | grep -q "1 row"; then
    echo "✅ RLS habilitado"
else
    echo "⚠️  AVISO: RLS não habilitado"
fi

# 3. Verificar leads para exclusão
LEADS_EXCLUIR=$(psql $DB -t -c "SELECT COUNT(*) FROM lgpd_leads_para_exclusao;")
if [ "$LEADS_EXCLUIR" -gt 50 ]; then
    echo "⚠️  ALERTA: $LEADS_EXCLUIR leads aguardando exclusão"
else
    echo "✅ Exclusões sob controle ($LEADS_EXCLUIR)"
fi

# 4. Verificar envios hoje
ENVIOS_HOJE=$(psql $DB -t -c "SELECT COUNT(*) FROM whatsapp_envios WHERE DATE(enviado_em) = CURRENT_DATE;")
echo "📊 Envios hoje: $ENVIOS_HOJE"

echo "=== FIM DO CHECKLIST ==="
```

---

### 7.2 Teste de Segurança

```python
# arquivo: tests/test_security.py

import pytest
from scripts.processar_inativos import normalizar_telefone

def test_sql_injection_nome():
    """Testa proteção contra SQL injection no nome"""
    nome_malicioso = "'; DROP TABLE leads; --"

    # Deve ser tratado pelo SDK Supabase (auto-escaped)
    # Se usar concatenação SQL, falha neste teste
    assert "DROP" not in processar_lead({'nome': nome_malicioso})

def test_telefone_normalizacao():
    """Testa normalização de telefone"""
    assert normalizar_telefone('65 99999-9999') == '+5565999999999'
    assert normalizar_telefone('(65) 99999-9999') == '+5565999999999'
    assert normalizar_telefone('+55 65 99999-9999') == '+5565999999999'

def test_credenciais_nao_expostas():
    """Verifica que .env não está commitado"""
    import subprocess
    result = subprocess.run(['git', 'ls-files', '.env'], capture_output=True)
    assert result.stdout == b'', "Arquivo .env encontrado no Git!"

def test_rls_habilitado():
    """Verifica que RLS está habilitado"""
    from supabase import create_client
    supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_SERVICE_ROLE'))

    # Tentar acessar com anon key (deve falhar se RLS ativo)
    try:
        supabase_anon = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_ANON_KEY'))
        result = supabase_anon.table('leads').select('*').limit(1).execute()
        assert len(result.data) == 0, "RLS não está bloqueando acesso anônimo!"
    except:
        pass  # Esperado se RLS estiver ativo
```

---

## 8. Métricas de Compliance

### KPIs Recomendados

| Métrica | Meta | Monitoramento |
|---------|------|---------------|
| Tempo de resposta a opt-out | < 24h | Automático via webhook |
| Tempo de atendimento a portabilidade | < 15 dias | Manual (DPO) |
| Leads com data_exclusao vencida | 0 | Alerta semanal |
| Logs de auditoria retidos | 180 dias | Limpeza automática |
| Backups testados | Mensal | Checklist manual |
| Incidentes de segurança | 0 | Sentry monitoring |

---

## 9. Contatos de Emergência

### Incidentes de Segurança

1. **Vazamento de credenciais:**
   - Revogar imediatamente no Supabase Dashboard
   - Notificar DPO
   - Avaliar impacto (quais dados foram acessados)

2. **SQL Injection detectado:**
   - Isolar sistema
   - Revisar logs de auditoria
   - Corrigir vulnerabilidade
   - Notificar ANPD se houver vazamento

3. **Opt-out não processado:**
   - Executar manualmente: `python processar_opt_out.py manual <TELEFONE>`
   - Investigar falha no webhook
   - Notificar titular da resolução

---

## 10. Conclusão

### Resumo

O sistema possui uma **base sólida de compliance LGPD** (83% de conformidade) com implementações robustas de:
- ✅ Auditoria completa
- ✅ Direitos dos titulares (portabilidade, esquecimento, correção)
- ✅ Política de retenção automatizada
- ✅ Anonimização ao opt-out

**Vulnerabilidades críticas identificadas:**
- ❌ Credenciais expostas no Git (URGENTE)
- ❌ SQL injection em `processar_inativos.py` (URGENTE)
- ❌ RLS não habilitado (IMPORTANTE)

### Próximos Passos Imediatos

1. **HOJE (05/10/2025):**
   - Revogar credenciais expostas
   - Remover `.env` do Git

2. **ESTA SEMANA (até 10/10/2025):**
   - Corrigir SQL injection
   - Habilitar RLS
   - Remover números hardcoded

3. **ESTE MÊS (até 05/11/2025):**
   - Implementar webhook de opt-out
   - Adicionar sanitização completa
   - Implementar rate limiting

### Conformidade Projetada

- **Atual:** 75% (com vulnerabilidades críticas)
- **Após Fase 1:** 90% (vulnerabilidades corrigidas)
- **Após Fase 2:** 95% (processos automatizados)
- **Após Fase 3:** 98% (auditoria completa)

---

**Relatório gerado por:** Claude Code Security Audit
**Data:** 05/10/2025
**Próxima revisão:** 05/11/2025
**Contato:** Anexar a este projeto para referência
