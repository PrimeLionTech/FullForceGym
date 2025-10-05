# 🏁 COMECE AQUI - Sistema WhatsApp Reativação

> **Guia de Navegação** - Encontre rapidamente o que você precisa

---

## 🎯 Qual é o seu objetivo?

### 📖 Quero ENTENDER o sistema
→ Leia: **[RESUMO_EXECUTIVO.md](RESUMO_EXECUTIVO.md)**
- Visão geral completa
- Status atual (60% completo)
- O que falta fazer
- Custos e arquitetura

---

### ⚡ Quero CONFIGURAR rapidamente (30 min)
→ Leia: **[GUIA_RAPIDO_1PAGINA.md](GUIA_RAPIDO_1PAGINA.md)**
- 3 passos simples
- Checklist de ação
- Comandos prontos

---

### 🔧 Quero o GUIA TÉCNICO completo
→ Leia: **[SISTEMA_WHATSAPP_COMPLETO.md](SISTEMA_WHATSAPP_COMPLETO.md)**
- Arquitetura detalhada
- Todos os componentes
- Troubleshooting
- Monitoramento

---

### ✅ Quero VALIDAR se está tudo OK
→ Execute:
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python validar_sistema.py
```
Deve mostrar: **5/5 ✓** (atualmente: 2/5 ✓)

---

### 🛡️ Quero saber sobre LGPD
→ Leia: **[SECURITY_LGPD.md](SECURITY_LGPD.md)**
- Conformidade legal
- Consentimento
- Opt-out
- Direitos do titular

---

### 🚀 Quero USAR o sistema agora

#### 1. Processar planilha Excel → SQL
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python processar_inativos.py
```

#### 2. Testar envio (1 mensagem)
```bash
python teste_envio.py
```

#### 3. Envio em lote (até 30)
```bash
python enviar_diario.py
```

---

## 📊 Status Atual do Sistema

| Componente | Status | Ação Necessária |
|------------|--------|----------------|
| Python + Deps | ✅ OK | Nenhuma |
| WAHA (WhatsApp) | ✅ OK | Nenhuma |
| Supabase Config | ❌ Pendente | Obter service_role key |
| Schema SQL | ❌ Pendente | Executar schema.sql |
| Leads Importados | ❌ Pendente | Processar planilha |

**Próximo passo:** [Configurar Supabase](#configurar-supabase) (10 minutos)

---

## 🔴 Pendências Críticas (Bloqueadores)

### 1. Configurar Supabase

**O que fazer:**
```bash
# 1. Obter chave
https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/settings/api
→ Copiar "service_role" key (NÃO "anon")

# 2. Editar .env
C:\Users\Lion\Desktop\FFGYM\scripts\.env
→ Colar na linha SUPABASE_SERVICE_ROLE=

# 3. Executar schema
https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/sql/new
→ Copiar/colar: supabase/schema.sql
→ RUN
```

**Tempo:** 10 minutos

---

## 📁 Estrutura de Documentação

```
FFGYM/
├─ START_HERE.md ⭐ VOCÊ ESTÁ AQUI
│
├─ GUIAS DE USO
│  ├─ RESUMO_EXECUTIVO.md          → Visão geral executiva
│  ├─ GUIA_RAPIDO_1PAGINA.md       → Setup rápido
│  └─ SISTEMA_WHATSAPP_COMPLETO.md → Documentação técnica master
│
├─ COMPLIANCE
│  └─ SECURITY_LGPD.md             → Conformidade legal
│
├─ SCRIPTS (scripts/)
│  ├─ validar_sistema.py           → Validação automática
│  ├─ processar_inativos.py        → Excel → SQL
│  ├─ teste_envio.py               → Teste 1 mensagem
│  └─ enviar_diario.py             → Envio em lote
│
└─ BANCO (supabase/)
   └─ schema.sql                   → Criar tabelas
```

---

## ⚡ Comandos Mais Usados

```bash
# Navegar para pasta scripts
cd C:\Users\Lion\Desktop\FFGYM\scripts

# Validar sistema completo
python validar_sistema.py

# Processar planilha
python processar_inativos.py

# Testar envio
python teste_envio.py

# Envio produção
python enviar_diario.py
```

---

## 🎓 Fluxo Recomendado (Primeira Vez)

1. **Ler documentação** (15 min)
   - START_HERE.md (este arquivo) ✓
   - RESUMO_EXECUTIVO.md

2. **Configurar infraestrutura** (30 min)
   - Obter Supabase key
   - Executar schema.sql
   - Validar: `python validar_sistema.py`

3. **Importar dados** (15 min)
   - Preparar planilha Excel
   - Processar: `python processar_inativos.py`
   - Importar SQL no Supabase

4. **Testar** (10 min)
   - Teste: `python teste_envio.py`
   - Produção: `python enviar_diario.py`

5. **Monitorar** (contínuo)
   - Ver logs no Supabase
   - Verificar respostas WhatsApp
   - Ajustar mensagens

**Total: ~70 minutos até produção**

---

## 📞 Precisa de Ajuda?

### Por tipo de problema:

**"Erro ao conectar Supabase"**
→ Verificar `scripts/.env` tem service_role key válida
→ Key deve começar com "eyJ" e ter 200+ caracteres

**"Nenhum lead encontrado"**
→ Executar `python processar_inativos.py`
→ Importar SQL gerado no Supabase

**"WAHA connection refused"**
→ Verificar Railway logs
→ Reconectar WhatsApp (QR Code)

**"Unicode error ao rodar script"**
→ Já corrigido em `teste_envio.py`
→ Outros scripts: remover emojis do console

### Documentação de Referência

- **Arquitetura:** SISTEMA_WHATSAPP_COMPLETO.md
- **LGPD:** SECURITY_LGPD.md
- **Status:** RESUMO_EXECUTIVO.md
- **Setup:** GUIA_RAPIDO_1PAGINA.md

---

## ✅ Checklist de Prontidão

Sistema está pronto quando **todos** os itens abaixo estiverem ✓:

```bash
Infraestrutura:
[ ] Python 3.12+ instalado                    # ✅ JÁ OK
[ ] Dependências instaladas                   # ✅ JÁ OK
[ ] Supabase service_role configurada         # ❌ PENDENTE
[ ] Schema SQL executado                      # ❌ PENDENTE
[ ] WAHA deployado e conectado               # ✅ JÁ OK

Dados:
[ ] Planilha Excel preparada                  # ❌ PENDENTE
[ ] Leads importados no banco                 # ❌ PENDENTE
[ ] Consentimento LGPD verificado            # ⚠️ CLIENTE

Testes:
[ ] python validar_sistema.py → 5/5 ✓        # Atual: 2/5 ✓
[ ] python teste_envio.py → sucesso          # ✅ JÁ TESTADO
[ ] python enviar_diario.py → lote OK        # ⏳ AGUARDANDO LEADS
```

**Quando todos ✓:** Sistema pronto para produção!

---

## 🚀 Próxima Ação Recomendada

**AGORA (10 min):**

1. Obter Supabase service_role key
2. Atualizar `scripts/.env`
3. Executar `schema.sql`
4. Validar: `python validar_sistema.py`

**Depois (15 min):**

1. Preparar planilha Excel com leads
2. Processar: `python processar_inativos.py`
3. Importar SQL gerado
4. Testar: `python enviar_diario.py`

---

## 💡 Dica Importante

**Documentação muito extensa?**

- Iniciante → **GUIA_RAPIDO_1PAGINA.md**
- Executivo → **RESUMO_EXECUTIVO.md**
- Técnico → **SISTEMA_WHATSAPP_COMPLETO.md**

**Só quer usar sem ler?**
```bash
python validar_sistema.py  # Ver o que falta
# Depois seguir instruções na tela
```

---

*Última atualização: 2025-10-05*
*Sistema versão: 1.0*
*Status: 60% completo (2/5 componentes OK)*

---

**🎯 Ação Imediata:** Abra **[GUIA_RAPIDO_1PAGINA.md](GUIA_RAPIDO_1PAGINA.md)** e siga os 3 passos.
