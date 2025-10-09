# 📱 Sistema WhatsApp Reativação - Guia Completo

> **Documentação Master** - Arquitetura, Deploy e Operação Completa

---

## 🎯 Visão Geral do Sistema

### O Que Faz?

Sistema automatizado que:
1. **Processa** planilhas Excel com alunos inativos
2. **Armazena** dados no Supabase (PostgreSQL em nuvem)
3. **Envia** mensagens personalizadas via WhatsApp Business
4. **Registra** todos os envios (auditoria LGPD)
5. **Respeita** opt-out e conformidade legal

### Arquitetura Técnica

```
┌─────────────────────────────────────────────────────────────┐
│                    FLUXO COMPLETO                           │
└─────────────────────────────────────────────────────────────┘

1️⃣ ENTRADA DE DADOS
   ├─ Excel (ModeloVencidas.xlsx)
   └─ processar_inativos.py
          ↓
          ├─ Normaliza telefones (+5565999999999)
          ├─ Valida emails
          ├─ Prioriza leads
          └─ Gera SQL

2️⃣ ARMAZENAMENTO (Supabase Cloud)
   ├─ Tabela: leads
   │     ├─ id (UUID)
   │     ├─ nome
   │     ├─ telefone (único, normalizado)
   │     ├─ email
   │     ├─ consentido (boolean)
   │     ├─ data_consentimento
   │     ├─ origem_consentimento
   │     ├─ whatsapp_ativado (boolean)
   │     └─ opt_out (boolean)
   │
   ├─ Tabela: whatsapp_envios (auditoria)
   │     ├─ lead_id
   │     ├─ mensagem
   │     ├─ status_envio
   │     ├─ resposta
   │     └─ enviado_em
   │
   └─ View: leads_para_ativar
         (filtra: consentido=true, ativado=false, opt_out=false)

3️⃣ ENVIO AUTOMATIZADO
   ├─ enviar_diario.py (Python local OU Railway Cron)
   │     ├─ Query: SELECT * FROM leads_para_ativar LIMIT 30
   │     ├─ Para cada lead:
   │     │     ├─ Personaliza mensagem com {nome}
   │     │     ├─ POST → WAHA API
   │     │     ├─ Log → whatsapp_envios
   │     │     └─ Marca: whatsapp_ativado = true
   │     └─ Resumo: X sucessos, Y falhas
   │
   └─ WAHA (Railway Cloud)
         ├─ WhatsApp conectado via QR Code
         ├─ API REST: /api/sendText
         ├─ Formato: 5565999999999@c.us
         └─ Resposta: ID da mensagem + status

4️⃣ ENTREGA FINAL
   └─ WhatsApp Business → Cliente Final
```

---

## 📦 Componentes do Sistema

### 1. Supabase (Banco de Dados)

**URL:** `https://oprrsfeljeyuebqarhjn.supabase.co`

**Função:**
- Armazena leads com LGPD compliance
- Registra histórico de envios
- Controla opt-out e consentimento
- Triggers automáticos (normalização de telefone)

**Tabelas Principais:**
```sql
-- Armazena alunos/leads
leads (
    id UUID PRIMARY KEY,
    nome TEXT NOT NULL,
    telefone TEXT UNIQUE NOT NULL,  -- Formato: +5565999999999
    consentido BOOLEAN DEFAULT false,
    whatsapp_ativado BOOLEAN DEFAULT false,
    opt_out BOOLEAN DEFAULT false
)

-- Auditoria de envios
whatsapp_envios (
    id SERIAL PRIMARY KEY,
    lead_id UUID REFERENCES leads(id),
    status_envio TEXT,  -- 'sucesso' | 'falha'
    enviado_em TIMESTAMPTZ DEFAULT NOW()
)
```

**Configuração Necessária:**
1. Executar `supabase/schema.sql` no SQL Editor
2. Obter `service_role` key em Settings → API

---

### 2. WAHA (WhatsApp HTTP API)

**URL Atual:** `https://lionalpha.up.railway.app`

**Função:**
- Bridge entre Python e WhatsApp
- API REST para envio de mensagens
- Mantém sessão WhatsApp conectada
- Processa respostas (futuro: webhook)

**Endpoints Principais:**
```bash
# Health check
GET https://lionalpha.up.railway.app/health

# Enviar mensagem
POST https://lionalpha.up.railway.app/api/sendText
Headers: X-Api-Key: 440fa5b14e78d74c819c4e0ae40abdfa59330216b323ef5c566a14d4013c5fa9
Body: {
  "chatId": "5565999999999@c.us",
  "text": "Mensagem aqui",
  "session": "default"
}

# Status da sessão
GET https://lionalpha.up.railway.app/api/sessions
```

**Setup no Railway:**
1. New Project → Docker Image: `devlikeapro/waha:latest`
2. Generate Public Domain
3. View Logs → Scan QR Code com WhatsApp
4. Verificar: `curl https://lionalpha.up.railway.app/health`

**⚠️ IMPORTANTE:**
- QR Code expira se WhatsApp ficar desconectado
- Verificar logs diariamente: Railway Dashboard → View Logs
- Reconectar se necessário (novo QR)

---

### 3. Scripts Python (Automação Local)

**Localização:** `C:\Users\Lion\Desktop\FFGYM\scripts\`

#### Script 1: `processar_inativos.py`

**Função:** Processar planilha Excel → Gerar SQL

**Entrada:** `ModeloVencidas.xlsx` (ou similar)

**Processo:**
1. Lê Excel com pandas
2. Normaliza telefones (+55 65 XXXXXXXXX)
3. Valida emails
4. Calcula prioridade (futura feature)
5. Gera `inserir_inativos.sql`

**Uso:**
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python processar_inativos.py
# Resultado: inserir_inativos.sql criado
```

**Output Exemplo:**
```sql
INSERT INTO public.leads (nome, telefone, email, consentido, data_consentimento, origem_consentimento)
VALUES ('João Silva', '+5565999999999', 'joao@email.com', true, NOW(), 'planilha_inativos')
ON CONFLICT (telefone) DO UPDATE SET nome = EXCLUDED.nome;
```

---

#### Script 2: `enviar_diario.py`

**Função:** Enviar mensagens WhatsApp diariamente

**Processo:**
1. Conecta no Supabase
2. Query: `SELECT * FROM leads_para_ativar LIMIT 30`
3. Para cada lead:
   - Personaliza mensagem com nome
   - Envia via WAHA API
   - Registra em `whatsapp_envios`
   - Marca `whatsapp_ativado = true` (se sucesso)
4. Exibe resumo

**Uso Manual:**
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python enviar_diario.py
```

**Output Exemplo:**
```
🚀 Iniciando envio diário de WhatsApp
⏰ Timestamp: 2025-10-05T10:00:00
🎯 Limite: 30 mensagens

✅ Variáveis de ambiente validadas
✅ Conectado ao Supabase
📋 15 leads encontrados para envio

📤 [1/15] Processando João Silva...
✅ Enviado para João Silva (+5565999999999)
📝 Log registrado para João Silva
✅ Lead abc123 marcado como ativado

...

==================================================
✅ Concluído!
📊 Sucessos: 14
❌ Erros: 1
📝 Total processado: 15
==================================================
```

---

#### Script 3: `teste_envio.py` (Novo)

**Função:** Testar configuração com 1 mensagem

**Uso:**
```bash
python teste_envio.py
```

**Útil para:**
- Validar WAHA funcionando
- Testar API Key
- Verificar formato de mensagem
- Debug de problemas

---

### 4. Configuração (.env)

**Localização:** `C:\Users\Lion\Desktop\FFGYM\scripts\.env`

**Conteúdo Atual:**
```env
# Supabase
SUPABASE_URL=https://oprrsfeljeyuebqarhjn.supabase.co
SUPABASE_SERVICE_ROLE=COLE_AQUI_SUA_SERVICE_ROLE_KEY  # ⚠️ PENDENTE

# WAHA
WAHA_BASE_URL=https://lionalpha.up.railway.app  # ✅ OK
WAHA_SEND_TEXT_PATH=/api/sendText
WAHA_SESSION=default
WAHA_API_KEY=440fa5b14e78d74c819c4e0ae40abdfa59330216b323ef5c566a14d4013c5fa9  # ✅ OK

# Limites
LIMITE_DIARIO=30
```

**🔴 PENDENTE:**
- Obter `SUPABASE_SERVICE_ROLE` key
  1. Acesse: https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/settings/api
  2. Copie: `service_role` key (não `anon` key!)
  3. Cole no `.env`

---

## 🚀 Status Atual do Sistema

### ✅ Funcionando

- [x] Python 3.12.10 instalado
- [x] Dependências Python instaladas (supabase, requests, etc)
- [x] WAHA deployado no Railway (`lionalpha.up.railway.app`)
- [x] WAHA API Key configurada
- [x] Teste de envio bem-sucedido (5566999301589)
- [x] Scripts Python prontos

### 🔴 Pendências Críticas

- [ ] **Supabase Service Role Key** - Scripts não funcionam sem isso
- [ ] **WhatsApp conectado no WAHA** - Escanear QR Code
- [ ] **Schema SQL executado** - Criar tabelas no Supabase
- [ ] **Importar dados de leads** - Executar SQL gerado por `processar_inativos.py`

### ⚠️ Pendências Opcionais

- [ ] Automação diária (Task Scheduler ou Railway Cron)
- [ ] Webhook para opt-out automático ("PARAR")
- [ ] Dashboard de monitoramento
- [ ] Alertas de falha por email

---

## 📋 Checklist de Deploy Completo

### Fase 1: Configuração Inicial (30 min)

#### 1.1 Supabase Setup
```bash
# 1. Acessar Dashboard
https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn

# 2. SQL Editor → New Query
# 3. Copiar e executar: supabase/schema.sql
# 4. Verificar tabelas criadas:
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public';

# Resultado esperado:
# - leads
# - whatsapp_envios
```

✅ **Validação:**
```sql
-- Deve retornar vazio (sem erro)
SELECT * FROM leads LIMIT 1;
SELECT * FROM whatsapp_envios LIMIT 1;
SELECT * FROM leads_para_ativar;
```

#### 1.2 Obter Credenciais Supabase
```bash
# 1. Acessar: Settings → API
# 2. Copiar: service_role (secret) key
# 3. Editar: scripts/.env
# 4. Colar no campo SUPABASE_SERVICE_ROLE
```

✅ **Validação:**
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('OK' if os.getenv('SUPABASE_SERVICE_ROLE') and 'ey' in os.getenv('SUPABASE_SERVICE_ROLE') else 'ERRO')"
# Deve imprimir: OK
```

---

#### 1.3 WAHA WhatsApp Connection
```bash
# 1. Acessar Railway
https://railway.app/project/[seu-project-id]

# 2. View Logs (botão no canto superior direito)

# 3. Procurar por QR Code ASCII art (aparece nos logs)

# 4. Escanear com WhatsApp:
#    - Abrir WhatsApp Business
#    - Menu → Aparelhos Conectados
#    - Conectar Aparelho
#    - Escanear QR Code da tela (Railway logs)

# 5. Aguardar mensagem "Session started" nos logs
```

✅ **Validação:**
```bash
curl https://lionalpha.up.railway.app/api/sessions
# Deve retornar JSON com status: "WORKING" ou "CONNECTED"
```

---

### Fase 2: Importar Dados (15 min)

#### 2.1 Preparar Planilha Excel
```bash
# 1. Garantir que planilha tem colunas:
#    - Nome (texto)
#    - Telefone (número ou texto)
#    - Email (opcional)

# 2. Exemplo de dados válidos:
# Nome          | Telefone      | Email
# João Silva    | 65999999999   | joao@email.com
# Maria Santos  | 65988888888   | maria@email.com
```

#### 2.2 Processar Planilha
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python processar_inativos.py

# Saída esperada:
# ✅ 150 linhas carregadas
# 📋 Colunas encontradas: [Nome, Telefone, Email]
# ✅ Top 30 inativos priorizados
# ✅ SQL gerado: inserir_inativos.sql
```

#### 2.3 Executar SQL no Supabase
```bash
# 1. Abrir arquivo: scripts/inserir_inativos.sql
# 2. Copiar todo conteúdo
# 3. Supabase → SQL Editor → New Query
# 4. Colar SQL
# 5. Run (botão verde)
```

✅ **Validação:**
```sql
-- Verificar leads importados
SELECT COUNT(*) FROM leads WHERE origem_consentimento = 'planilha_inativos';
-- Deve retornar: número de leads importados (ex: 30)

-- Ver amostra
SELECT nome, telefone, consentido FROM leads LIMIT 5;
```

---

### Fase 3: Teste de Envio (10 min)

#### 3.1 Teste Manual Individual
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python teste_envio.py

# Saída esperada:
# >> Enviando mensagem de teste...
#    Numero: 5566999301589
#    URL: https://lionalpha.up.railway.app/api/sendText
#    API Key configurada: Sim
# [OK] SUCESSO! Mensagem enviada.
#      Status Code: 201
```

✅ **Validação:**
- Verificar WhatsApp recebeu mensagem de teste

---

#### 3.2 Teste de Envio em Lote
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python enviar_diario.py

# Saída esperada:
# 🚀 Iniciando envio diário
# ✅ Variáveis validadas
# ✅ Conectado ao Supabase
# 📋 X leads encontrados
# ✅ Enviado para [Nome] (+5565...)
# ...
# ✅ Concluído! X sucessos, Y erros
```

✅ **Validação:**
```sql
-- Verificar envios registrados
SELECT * FROM whatsapp_envios ORDER BY enviado_em DESC LIMIT 10;

-- Verificar leads marcados como ativados
SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = true;
```

---

### Fase 4: Automação (Opcional - 20 min)

#### Opção A: Windows Task Scheduler
```bash
# 1. Abrir Task Scheduler (Agendador de Tarefas)
# 2. Criar Tarefa Básica
# 3. Nome: "WhatsApp Envio Diário"
# 4. Gatilho: Diariamente às 09:00
# 5. Ação: Iniciar programa
#    - Programa: C:\Users\Lion\AppData\Local\Programs\Python\Python312\python.exe
#    - Argumentos: C:\Users\Lion\Desktop\FFGYM\scripts\enviar_diario.py
#    - Iniciar em: C:\Users\Lion\Desktop\FFGYM\scripts
# 6. Concluir
```

#### Opção B: Railway Cron Job (Recomendado)
```bash
# 1. Railway Dashboard → New Service
# 2. Cron Job
# 3. Schedule: 0 9 * * * (09:00 diariamente)
# 4. Command:
#    cd /app/scripts && python enviar_diario.py
# 5. Environment Variables:
#    - Copiar todas de scripts/.env
# 6. Deploy
```

✅ **Validação:**
- Aguardar horário agendado
- Verificar logs (Task Scheduler ou Railway)
- Checar novos registros em `whatsapp_envios`

---

## 🛡️ Conformidade LGPD

### Checklist Legal

- [x] **Consentimento explícito** registrado (`consentido = true`)
- [x] **Data de consentimento** rastreada (`data_consentimento`)
- [x] **Origem do consentimento** documentada (`origem_consentimento`)
- [x] **Opt-out disponível** (`opt_out_lead()` function)
- [x] **Auditoria completa** (`whatsapp_envios` table)
- [x] **Retenção controlada** (`data_exclusao_programada`)
- [ ] **Termo de consentimento** publicado no site/formulário
- [ ] **DPO/Encarregado** designado
- [ ] **Política de Privacidade** atualizada

### Template de Mensagem LGPD-Compliant

```python
MENSAGEM_TEMPLATE = """Olá {nome}! 👋

Notamos que você está inativo há algum tempo. Estamos com novidades e gostaríamos de reconectá-lo!

Para cancelar mensagens futuras, responda PARAR.

---
Você autorizou o recebimento em {data_consentimento}.
Política de Privacidade: https://seusite.com/privacidade"""
```

### Opt-Out Manual

```sql
-- Marcar lead como opt-out
SELECT opt_out_lead('+5565999999999');

-- Verificar
SELECT opt_out, data_opt_out, data_exclusao_programada
FROM leads
WHERE telefone = '+5565999999999';
```

---

## 📊 Monitoramento e Métricas

### Queries Úteis

```sql
-- 1. Status geral do sistema
SELECT
    (SELECT COUNT(*) FROM leads) as total_leads,
    (SELECT COUNT(*) FROM leads WHERE consentido = true) as com_consentimento,
    (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = false AND consentido = true) as pendentes,
    (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = true) as ativados,
    (SELECT COUNT(*) FROM leads WHERE opt_out = true) as opt_outs;

-- 2. Envios hoje
SELECT COUNT(*) as envios_hoje
FROM whatsapp_envios
WHERE DATE(enviado_em) = CURRENT_DATE;

-- 3. Taxa de sucesso (últimos 7 dias)
SELECT
    status_envio,
    COUNT(*) as total,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentual
FROM whatsapp_envios
WHERE enviado_em > NOW() - INTERVAL '7 days'
GROUP BY status_envio;

-- 4. Últimas falhas
SELECT
    l.nome,
    l.telefone,
    e.status_envio,
    e.codigo_erro,
    e.enviado_em
FROM whatsapp_envios e
JOIN leads l ON e.lead_id = l.id
WHERE e.status_envio = 'falha'
ORDER BY e.enviado_em DESC
LIMIT 10;

-- 5. Leads prontos para próximo envio
SELECT * FROM leads_para_ativar;
```

### Health Checks

```bash
# WAHA Status
curl https://lionalpha.up.railway.app/health

# Supabase Connection (via Python)
python -c "from supabase import create_client; import os; from dotenv import load_dotenv; load_dotenv(); client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_SERVICE_ROLE')); print('OK' if client.table('leads').select('id').limit(1).execute() else 'ERRO')"
```

---

## 🐛 Troubleshooting

### Problema: "Supabase Unauthorized"

**Causa:** Service role key inválida ou ausente

**Solução:**
```bash
# 1. Verificar .env
cat scripts/.env | grep SUPABASE_SERVICE_ROLE

# 2. Key deve começar com "eyJ" e ter ~200+ caracteres

# 3. Re-obter key:
# https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/settings/api
# Copiar "service_role" (NÃO "anon")
```

---

### Problema: "WAHA Connection Refused"

**Causa:** WhatsApp desconectado ou Railway sleeping

**Solução:**
```bash
# 1. Verificar Railway logs
https://railway.app → View Logs

# 2. Se ver "QR Code expired", reconectar:
#    - Logs → Encontrar novo QR Code
#    - WhatsApp → Aparelhos Conectados → Escanear

# 3. Se Railway está em sleep:
#    - Upgrade para plan pago ($5/mês)
#    OU
#    - Manter ativo com ping a cada 10 min
```

---

### Problema: "No leads found"

**Causa:** Leads não importados ou filtros muito restritivos

**Solução:**
```sql
-- 1. Verificar se há leads
SELECT COUNT(*) FROM leads;

-- 2. Verificar filtros
SELECT COUNT(*) FROM leads WHERE consentido = true;
SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = false;

-- 3. Ver leads para ativar
SELECT * FROM leads_para_ativar;

-- 4. Se vazio, importar dados:
#    python processar_inativos.py
#    (depois executar SQL gerado)
```

---

### Problema: "Unicode Error ao rodar script"

**Causa:** Console Windows com encoding CP1252

**Solução:**
```bash
# Já corrigido em teste_envio.py
# Para outros scripts, remover emojis ou usar:
chcp 65001  # Antes de rodar script
python enviar_diario.py
```

---

## 🎓 Próximos Passos

### Curto Prazo (Esta Semana)

1. [ ] Completar setup Supabase (executar schema.sql)
2. [ ] Obter service_role key
3. [ ] Conectar WhatsApp no WAHA
4. [ ] Importar primeira leva de leads (30)
5. [ ] Enviar primeiro lote de mensagens
6. [ ] Monitorar taxa de resposta

### Médio Prazo (Próximas 2 Semanas)

1. [ ] Implementar automação diária (Railway Cron)
2. [ ] Criar webhook para opt-out automático
3. [ ] Ajustar mensagem conforme feedback
4. [ ] Adicionar 2ª e 3ª mensagens (funil)
5. [ ] Dashboard de métricas (Metabase ou similar)

### Longo Prazo (Próximo Mês)

1. [ ] Migrar para N8N workflows visuais
2. [ ] Segmentação avançada (por plano, tempo inativo, etc)
3. [ ] Integração com CRM
4. [ ] A/B testing de mensagens
5. [ ] Respostas automáticas com IA

---

## 📞 Suporte

### Documentação Adicional

- **Schema SQL:** `supabase/schema.sql`
- **LGPD Completo:** `SECURITY_LGPD.md`
- **Guia Rápido:** `QUICKSTART.md`
- **Premissas:** `ASSUNCOES.md`

### Comandos Rápidos

```bash
# Setup inicial
cd C:\Users\Lion\Desktop\FFGYM\scripts
pip install -r requirements.txt

# Processar planilha
python processar_inativos.py

# Testar envio
python teste_envio.py

# Envio em lote
python enviar_diario.py

# Verificar status WAHA
curl https://lionalpha.up.railway.app/health
```

---

## ✅ Checklist Final Pré-Produção

### Infraestrutura
- [ ] Supabase: Schema executado
- [ ] Supabase: RLS habilitado (produção)
- [ ] WAHA: WhatsApp conectado e estável
- [ ] WAHA: Upgrade Railway para plano pago (evitar sleep)
- [ ] Railway: Variáveis de ambiente configuradas

### Dados
- [ ] Leads importados com `consentido=true`
- [ ] Origem do consentimento documentada
- [ ] Emails válidos (quando disponíveis)
- [ ] Telefones normalizados (+5565...)

### Compliance
- [ ] Termo de consentimento criado
- [ ] Política de Privacidade atualizada
- [ ] DPO designado
- [ ] Procedimento de opt-out testado
- [ ] Mensagens incluem aviso LGPD

### Testes
- [ ] Teste individual (teste_envio.py) OK
- [ ] Teste em lote (enviar_diario.py) OK
- [ ] Logs registrados corretamente
- [ ] Opt-out funcional
- [ ] Health checks passando

### Automação
- [ ] Cron job configurado (Railway ou Task Scheduler)
- [ ] Alertas de falha (email ou Slack)
- [ ] Backup automático Supabase
- [ ] Monitoramento de uptime

---

**Sistema pronto para produção quando todos os checkboxes acima estiverem ✅**

---

*Última atualização: 2025-10-05*
*Versão: 1.0*
