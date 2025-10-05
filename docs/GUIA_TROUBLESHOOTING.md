# Guia de Troubleshooting - FFGYM WhatsApp Reativacao

Guia completo para diagnosticar e resolver problemas comuns do sistema.

## Indice Rapido

1. [Mensagens nao estao sendo enviadas](#1-mensagens-nao-estao-sendo-enviadas)
2. [WAHA desconectado](#2-waha-desconectado)
3. [Numeros invalidos](#3-numeros-invalidos)
4. [Erros de conexao Supabase](#4-erros-de-conexao-supabase)
5. [Task Scheduler nao executa](#5-task-scheduler-nao-executa)
6. [Erros de dependencias Python](#6-erros-de-dependencias-python)
7. [Problemas de performance](#7-problemas-de-performance)
8. [Codigos de erro WAHA](#tabela-de-codigos-de-erro-waha)

---

## 1. Mensagens nao estao sendo enviadas

### Sintomas
- Script executa sem erros, mas leads continuam com `whatsapp_ativado=false`
- Logs mostram "0 mensagens enviadas"
- Tabela `whatsapp_envios` vazia ou sem novos registros

### Diagnostico Passo-a-Passo

#### Passo 1: Verificar se ha leads pendentes

```sql
-- Executar no Supabase SQL Editor
SELECT COUNT(*) as total_pendentes FROM leads_para_ativar;
```

**Resultado esperado**: Numero > 0

**Se retornar 0**:
```sql
-- Verificar leads disponiveis
SELECT
    COUNT(*) FILTER (WHERE consentido = false) as sem_consentimento,
    COUNT(*) FILTER (WHERE opt_out = true) as opt_out_ativo,
    COUNT(*) FILTER (WHERE whatsapp_ativado = true) as ja_ativados,
    COUNT(*) as total
FROM leads;
```

**Solucoes**:
- Se `sem_consentimento > 0`: Atualizar leads com consentimento
  ```sql
  UPDATE leads SET consentido = true, data_consentimento = NOW()
  WHERE id IN (SELECT id FROM leads WHERE consentido = false LIMIT 10);
  ```
- Se `ja_ativados = total`: Resetar alguns leads para teste
  ```sql
  UPDATE leads SET whatsapp_ativado = false
  WHERE id IN (SELECT id FROM leads ORDER BY created_at DESC LIMIT 5);
  ```

#### Passo 2: Verificar variavel de ambiente LIMITE_DIARIO

```bash
# Verificar arquivo .env
cd C:\Users\Lion\Desktop\FFGYM\ops
type .env | findstr LIMITE_DIARIO
```

**Resultado esperado**: `LIMITE_DIARIO=30`

**Se ausente**: Adicionar linha ao arquivo `.env`

#### Passo 3: Testar conexao com WAHA

```bash
# Teste manual de health check
curl https://seu-waha.railway.app/health
```

**Resultado esperado**:
```json
{"status": "ok", "version": "2024.x.x"}
```

**Se falhar**: Veja secao [WAHA desconectado](#2-waha-desconectado)

#### Passo 4: Executar script manualmente com logs detalhados

```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python enviar_diario.py
```

**Analisar output**:
- `Carregando variaveis de ambiente...` - OK
- `Conectando ao Supabase...` - OK
- `Buscando leads para ativar (limite: X)...` - OK
- `Encontrados X leads para processar` - Deve ser > 0

**Erros comuns**:
- `ModuleNotFoundError`: Ver [Erros de dependencias](#6-erros-de-dependencias-python)
- `Unauthorized`: Ver [Erros Supabase](#4-erros-de-conexao-supabase)
- `Connection refused`: Ver [WAHA desconectado](#2-waha-desconectado)

#### Passo 5: Verificar logs em whatsapp_envios

```sql
-- Ver ultimos 10 envios (sucessos e falhas)
SELECT
    enviado_em,
    status_envio,
    resposta_api
FROM whatsapp_envios
ORDER BY enviado_em DESC
LIMIT 10;
```

**Analisar `resposta_api`**:
- `{"messageId": "..."}` - Sucesso
- `{"error": "..."}` - Falha (ver tabela de erros)

---

## 2. WAHA desconectado

### Sintomas
- Erros `Connection refused` ou `Session not found`
- Mensagens retornam `status_envio='falha'`
- Logs WAHA mostram "Session default not authenticated"

### Diagnostico e Solucao

#### Passo 1: Verificar status do container Railway

1. Acessar: https://railway.app/dashboard
2. Selecionar projeto WAHA
3. Verificar tab "Deployments"

**Status esperado**: "Active" (bolinha verde)

**Se "Crashed"**:
- Clicar em "View Logs"
- Procurar por erros de OOM (Out of Memory) ou crash
- **Solucao**: Redeploy manual
  ```
  Click "Deploy" > "Redeploy"
  ```

#### Passo 2: Reconectar sessao WhatsApp

1. No Railway, clicar em "View Logs"
2. Procurar por QR Code ASCII art (aparece nos primeiros minutos apos deploy)

**Se QR Code nao aparece**:
```bash
# Forcar nova sessao via API
curl -X DELETE https://seu-waha.railway.app/api/sessions/default
```

3. Aguardar 30 segundos e verificar logs novamente
4. Scanear QR Code com WhatsApp:
   - Abrir WhatsApp > Configuracoes > Dispositivos Conectados
   - Conectar Dispositivo > Escanear QR Code

#### Passo 3: Validar sessao ativa

```bash
# Listar sessoes
curl https://seu-waha.railway.app/api/sessions

# Resultado esperado:
# [{"name": "default", "status": "WORKING"}]
```

**Status possiveis**:
- `WORKING` - OK, pronto para enviar
- `SCAN_QR_CODE` - Aguardando scan
- `FAILED` - Erro critico, redeploy necessario

#### Passo 4: Testar envio manual

```bash
# Testar com seu proprio numero
curl -X POST https://seu-waha.railway.app/api/sendText \
  -H "Content-Type: application/json" \
  -d "{\"chatId\": \"5565999999999@c.us\", \"text\": \"Teste WAHA\", \"session\": \"default\"}"
```

**Resultado esperado**:
```json
{"id": "true_5565999999999@c.us_...", "timestamp": 1234567890}
```

---

## 3. Numeros invalidos

### Sintomas
- Leads inseridos mas nao aparecem em `leads_para_ativar`
- Erros "Invalid phone number format"
- Campo `telefone` com valores estranhos (NULL, letras, etc)

### Diagnostico

#### Passo 1: Verificar formato de telefones no banco

```sql
-- Listar 10 telefones para inspecao
SELECT id, nome, telefone FROM leads ORDER BY created_at DESC LIMIT 10;
```

**Formato correto**: `+5565999999999` (11 digitos para celular, 10 para fixo)

**Formatos incorretos**:
- `(65) 99999-9999` - Tem parenteses e hifens
- `65 999999999` - Sem codigo do pais
- `5565999999999` - Sem sinal de +
- `NULL` - Vazio

#### Passo 2: Identificar telefones problematicos

```sql
-- Telefones que nao seguem padrao E.164
SELECT id, nome, telefone
FROM leads
WHERE
    telefone IS NULL
    OR telefone NOT LIKE '+55%'
    OR LENGTH(telefone) NOT BETWEEN 13 AND 14
ORDER BY created_at DESC;
```

### Solucoes

#### Solucao 1: Corrigir manualmente via SQL

```sql
-- Adicionar + no inicio se ausente
UPDATE leads
SET telefone = '+' || telefone
WHERE telefone NOT LIKE '+%' AND telefone ~ '^[0-9]+$';

-- Remover espacos e caracteres especiais
UPDATE leads
SET telefone = REGEXP_REPLACE(telefone, '[^0-9+]', '', 'g')
WHERE telefone ~ '[^0-9+]';

-- Garantir codigo do pais +55
UPDATE leads
SET telefone = '+55' || SUBSTRING(telefone FROM 3)
WHERE telefone LIKE '+0%' OR telefone LIKE '0%';
```

#### Solucao 2: Reprocessar Excel

1. Abrir arquivo Excel original
2. Verificar coluna de telefone
3. Executar novamente:
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python processar_inativos.py
```

4. Revisar `inserir_inativos.sql` gerado
5. Procurar por linhas com telefones estranhos
6. Corrigir manualmente se necessario

#### Solucao 3: Criar funcao de limpeza

```sql
-- Criar funcao de normalizacao avancada
CREATE OR REPLACE FUNCTION limpar_telefone(tel TEXT)
RETURNS TEXT AS $$
BEGIN
    -- Remove tudo exceto numeros
    tel := REGEXP_REPLACE(tel, '[^0-9]', '', 'g');

    -- Adiciona +55 se nao tiver codigo do pais
    IF LENGTH(tel) <= 11 THEN
        tel := '55' || tel;
    END IF;

    -- Adiciona + no inicio
    RETURN '+' || tel;
END;
$$ LANGUAGE plpgsql;

-- Aplicar em lote
UPDATE leads SET telefone = limpar_telefone(telefone)
WHERE telefone IS NOT NULL;
```

---

## 4. Erros de conexao Supabase

### Sintomas
- `supabase.exceptions.APIError: Unauthorized`
- `Connection timeout`
- `Database connection failed`

### Diagnostico

#### Passo 1: Verificar credenciais em .env

```bash
cd C:\Users\Lion\Desktop\FFGYM\ops
type .env
```

**Verificar**:
1. `SUPABASE_URL` termina com `.supabase.co` (nao `.supabase.com`)
2. `SUPABASE_SERVICE_ROLE` comeca com `eyJ...` (JWT token)
3. **NAO** esta usando `SUPABASE_ANON_KEY` (essa chave e publica, nao tem permissao)

#### Passo 2: Testar credenciais via curl

```bash
curl "https://eiqzckhcmmfyddruaxdj.supabase.co/rest/v1/leads?limit=1" \
  -H "apikey: SUA_SERVICE_ROLE_KEY" \
  -H "Authorization: Bearer SUA_SERVICE_ROLE_KEY"
```

**Resultado esperado**: JSON com 1 lead

**Se retornar 401 Unauthorized**:
1. Acessar: https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj/settings/api
2. Copiar novamente o `service_role` key (revelar secret)
3. Atualizar `.env`

#### Passo 3: Verificar RLS (Row Level Security)

```sql
-- Verificar se RLS esta bloqueando service_role
SELECT tablename, rowsecurity FROM pg_tables
WHERE schemaname = 'public' AND tablename IN ('leads', 'whatsapp_envios');
```

**Se `rowsecurity = true`**:
```sql
-- Criar policy para service_role
CREATE POLICY "service_role_all_access" ON public.leads
FOR ALL TO service_role USING (true);

CREATE POLICY "service_role_all_access" ON public.whatsapp_envios
FOR ALL TO service_role USING (true);
```

---

## 5. Task Scheduler nao executa

### Sintomas
- Script funciona manualmente, mas nao roda automaticamente
- Tarefa aparece como "Disabled" no Task Scheduler
- Ultima execucao mostra erro 0x1 ou 0x2

### Diagnostico

#### Passo 1: Verificar se tarefa existe

1. Abrir Task Scheduler: `Win + R` > `taskschd.msc`
2. Procurar tarefa "EnviarWhatsAppDiario" ou similar

**Se nao existir**:
```bash
# Executar como Administrador
cd C:\Users\Lion\Desktop\FFGYM\scripts
criar_tarefa_agendada.bat
```

#### Passo 2: Verificar configuracoes da tarefa

1. Clicar direito na tarefa > Properties
2. Tab "General":
   - [ ] "Run whether user is logged on or not"
   - [ ] "Run with highest privileges"
3. Tab "Triggers":
   - Daily, 09:00 AM
   - [ ] Enabled
4. Tab "Actions":
   - Program: `C:\Python310\python.exe`
   - Arguments: `C:\Users\Lion\Desktop\FFGYM\scripts\enviar_diario.py`
   - Start in: `C:\Users\Lion\Desktop\FFGYM\scripts`

#### Passo 3: Testar execucao manual

1. Clicar direito na tarefa > "Run"
2. Verificar "Last Run Result"

**Codigos de erro**:
- `0x0` - Sucesso
- `0x1` - Erro generico (verificar logs)
- `0x2` - File not found (caminho incorreto)
- `0x41301` - Task still running (timeout)

#### Passo 4: Habilitar logs detalhados

1. Task Scheduler > View > "Show Hidden Tasks"
2. Clicar direito na tarefa > Properties
3. Tab "Settings":
   - [ ] "If the task fails, restart every: 1 minute"
   - Attempts: 3
4. Tab "History" (habilitar se desabilitado)

---

## 6. Erros de dependencias Python

### Sintomas
- `ModuleNotFoundError: No module named 'supabase'`
- `ImportError: cannot import name 'create_client'`
- Script nao executa

### Solucoes

#### Solucao 1: Reinstalar dependencias

```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
pip install -r requirements.txt --upgrade --force-reinstall
```

#### Solucao 2: Verificar versao do Python

```bash
python --version
# Deve ser Python 3.8 ou superior
```

**Se Python < 3.8**: Instalar versao mais recente de python.org

#### Solucao 3: Usar ambiente virtual

```bash
cd C:\Users\Lion\Desktop\FFGYM
python -m venv venv
venv\Scripts\activate
pip install -r scripts\requirements.txt
```

**Atualizar Task Scheduler**:
- Program: `C:\Users\Lion\Desktop\FFGYM\venv\Scripts\python.exe`

---

## 7. Problemas de performance

### Sintomas
- Script demora mais de 5 minutos para executar
- Timeout no Supabase
- Railway WAHA com CPU 100%

### Diagnostico e Otimizacao

#### Problema 1: Query lenta no Supabase

```sql
-- Verificar plano de execucao
EXPLAIN ANALYZE
SELECT * FROM leads_para_ativar LIMIT 30;
```

**Solucao**: Criar indices
```sql
CREATE INDEX IF NOT EXISTS idx_leads_composite
ON leads(consentido, opt_out, whatsapp_ativado)
WHERE consentido = true AND opt_out = false;
```

#### Problema 2: Rate limiting WAHA

**Sintoma**: Muitos erros 429 (Too Many Requests)

**Solucao**: Aumentar delay entre mensagens
```python
# Em enviar_diario.py
import time
time.sleep(3)  # Aumentar de 2s para 3s
```

#### Problema 3: Container WAHA com pouca memoria

1. Acessar Railway > Settings > Resources
2. Aumentar Memory Limit: 512MB -> 1GB
3. Redeploy

---

## Tabela de Codigos de Erro WAHA

| Codigo | Erro | Causa | Solucao |
|--------|------|-------|---------|
| 400 | Bad Request | JSON malformado ou campos faltando | Verificar formato: `{chatId, text, session}` |
| 401 | Unauthorized | API key invalida (se configurada) | Verificar `X-Api-Key` header |
| 404 | Session Not Found | Sessao "default" nao existe | Criar sessao: `POST /api/sessions` |
| 408 | Request Timeout | WAHA nao conseguiu enviar em 30s | Verificar conexao WhatsApp Web |
| 429 | Too Many Requests | Rate limit excedido (>20 msgs/min) | Adicionar delay de 3-5s entre envios |
| 500 | Internal Server Error | Erro no container WAHA | Verificar logs Railway, considerar redeploy |
| 503 | Service Unavailable | Container reiniciando ou sem recursos | Aguardar 1min ou aumentar memoria Railway |

### Exemplo de resposta de erro

```json
{
  "error": "Session 'default' not found",
  "statusCode": 404,
  "message": "Please create session first using POST /api/sessions"
}
```

---

## Procedimentos de Emergencia

### Emergencia 1: Sistema completamente parado

**Checklist de recuperacao**:
1. [ ] Verificar Supabase online: https://status.supabase.com
2. [ ] Verificar Railway online: https://railway.app/status
3. [ ] Testar conexao internet local
4. [ ] Redeploy WAHA no Railway
5. [ ] Re-scanear QR Code WhatsApp
6. [ ] Executar script manualmente
7. [ ] Verificar logs detalhados

### Emergencia 2: Leads sendo enviados duplicados

**Causa**: `whatsapp_ativado` nao esta sendo marcado como `true`

**Solucao imediata**:
```sql
-- Marcar manualmente todos os envios de hoje como ativados
UPDATE leads
SET whatsapp_ativado = true
WHERE id IN (
    SELECT DISTINCT lead_id FROM whatsapp_envios
    WHERE DATE(enviado_em) = CURRENT_DATE
);
```

### Emergencia 3: LGPD - Usuario solicita exclusao imediata

**Procedimento**:
```sql
-- 1. Registrar opt-out
SELECT opt_out_lead('+5565999999999');

-- 2. Excluir imediatamente (nao aguardar 30 dias)
DELETE FROM leads WHERE telefone = '+5565999999999';
-- Cascade automaticamente exclui whatsapp_envios

-- 3. Confirmar exclusao
SELECT * FROM leads WHERE telefone = '+5565999999999';
-- Resultado esperado: 0 rows
```

---

## Contatos de Suporte

- **Documentacao WAHA**: https://waha.devlike.pro/docs
- **Supabase Support**: https://supabase.com/dashboard/support
- **Railway Discord**: https://discord.gg/railway

---

## Checklist Pre-Diagnostico

Antes de investigar problemas, sempre executar:

```bash
# 1. Verificar health do sistema
curl https://seu-waha.railway.app/health

# 2. Contar leads pendentes
# (executar no Supabase SQL Editor)
SELECT COUNT(*) FROM leads_para_ativar;

# 3. Verificar ultimos logs
# (executar no Supabase SQL Editor)
SELECT * FROM whatsapp_envios ORDER BY enviado_em DESC LIMIT 5;

# 4. Testar script manualmente
cd C:\Users\Lion\Desktop\FFGYM\scripts
python enviar_diario.py

# 5. Verificar variaveis de ambiente
cd C:\Users\Lion\Desktop\FFGYM\ops
type .env | findstr "SUPABASE_URL WAHA_BASE_URL LIMITE_DIARIO"
```

---

**Ultima atualizacao**: 2025-10-05
**Versao**: 1.0
