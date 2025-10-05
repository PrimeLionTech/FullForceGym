# 🚀 Sistema WhatsApp - Guia Rápido 1 Página

## O Que É?
Sistema automatizado que envia mensagens WhatsApp personalizadas para alunos inativos, com total conformidade LGPD.

---

## ⚡ Setup em 3 Passos (30 min)

### 1️⃣ CONFIGURAR SUPABASE (10 min)

```bash
# A. Obter chave de acesso
1. Acesse: https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/settings/api
2. Copie: "service_role" key (começa com "eyJ")

# B. Atualizar configuração
1. Abra: C:\Users\Lion\Desktop\FFGYM\scripts\.env
2. Cole a chave na linha:
   SUPABASE_SERVICE_ROLE=sua-chave-aqui

# C. Criar tabelas
1. Acesse: https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/sql/new
2. Copie TODO conteúdo de: C:\Users\Lion\Desktop\FFGYM\supabase\schema.sql
3. Cole no SQL Editor → RUN
```

---

### 2️⃣ IMPORTAR LEADS (10 min)

```bash
# A. Preparar planilha Excel
- Colunas: Nome | Telefone | Email
- Exemplo: João Silva | 65999999999 | joao@email.com
- Salvar como: ModeloVencidas.xlsx

# B. Processar planilha
cd C:\Users\Lion\Desktop\FFGYM\scripts
python processar_inativos.py
# → Gera: inserir_inativos.sql

# C. Importar para banco
1. Abrir: inserir_inativos.sql (revisar dados)
2. Copiar conteúdo
3. Supabase SQL Editor → Colar → RUN
```

---

### 3️⃣ TESTAR E ENVIAR (10 min)

```bash
# A. Validar tudo
python validar_sistema.py
# → Deve mostrar: 5/5 ✓

# B. Teste individual
python teste_envio.py
# → Verifica WhatsApp no seu celular

# C. Envio em lote
python enviar_diario.py
# → Envia para até 30 leads
```

---

## 📱 Conectar WhatsApp da Cliente

```bash
1. Acesse Railway: https://railway.app
2. Projeto WAHA → View Logs
3. Procure QR Code ASCII nos logs
4. WhatsApp Business → Aparelhos Conectados → Escanear
5. Aguarde "Session: WORKING" nos logs
```

---

## 🎯 Status Atual

| Item | Status |
|------|--------|
| Python instalado | ✅ OK |
| Dependências instaladas | ✅ OK |
| WAHA deployado | ✅ OK |
| WhatsApp conectado | ✅ OK |
| Supabase configurado | ❌ **PENDENTE** |
| Leads importados | ❌ **PENDENTE** |

**Ação imediata:** Completar passos 1 e 2 acima

---

## 📊 Arquitetura Simplificada

```
Excel → processar.py → Supabase (PostgreSQL)
                            ↓
                      enviar.py
                            ↓
                    WAHA (Railway)
                            ↓
                     WhatsApp → Alunos
```

---

## 🛡️ LGPD Compliance

- ✅ Sistema rastreia consentimento
- ✅ Permite opt-out ("PARAR")
- ✅ Auditoria completa de envios
- ⚠️ Cliente deve ter Termo de Consentimento válido

---

## 🚨 Comandos de Emergência

```bash
# Validar sistema
python validar_sistema.py

# Ver status WAHA
curl https://lionalpha.up.railway.app/health

# Contar leads pendentes (SQL no Supabase)
SELECT COUNT(*) FROM leads_para_ativar;

# Ver últimos envios
SELECT * FROM whatsapp_envios ORDER BY enviado_em DESC LIMIT 10;
```

---

## 💰 Custos

- **Supabase:** Grátis (até 500MB)
- **Railway:** $5/mês (sem sleep)
- **WhatsApp:** Grátis
- **TOTAL:** $5/mês

---

## 📞 Documentação Completa

- **SISTEMA_WHATSAPP_COMPLETO.md** → Guia técnico detalhado
- **RESUMO_EXECUTIVO.md** → Visão geral e status
- **SECURITY_LGPD.md** → Compliance legal

---

## ✅ Checklist Pré-Produção

```
Infraestrutura:
[ ] Supabase configurado (service_role key)
[ ] Schema SQL executado
[ ] WhatsApp conectado no WAHA

Dados:
[ ] Planilha Excel preparada
[ ] Leads importados no banco
[ ] Consentimento LGPD validado

Testes:
[ ] python validar_sistema.py → 5/5 ✓
[ ] python teste_envio.py → Mensagem recebida
[ ] python enviar_diario.py → Lote enviado

Produção:
[ ] Mensagem final aprovada
[ ] Automação configurada (opcional)
[ ] Monitoramento ativo
```

---

## 🎯 Próximo Passo

**AGORA:**
```bash
1. Obter Supabase service_role key
2. Atualizar scripts/.env
3. Executar schema.sql
4. python validar_sistema.py
```

**Tempo:** 10 minutos
**Resultado:** Sistema 100% funcional

---

*Versão: 1.0 | Data: 2025-10-05*
