# Índice - Sistema de Monitoramento FFGYM

Guia de navegação rápida de todos os arquivos e recursos do sistema de monitoramento.

## 📁 Estrutura de Arquivos

```
C:\Users\Lion\Desktop\FFGYM\
│
├── 📄 Documentação Principal
│   ├── GUIA_MONITORAMENTO.md              # 📖 Guia completo de monitoramento
│   ├── QUICK_REFERENCE_MONITORAMENTO.md   # ⚡ Referência rápida
│   ├── INDEX_MONITORAMENTO.md             # 📇 Este arquivo
│   └── SCREENSHOTS_SIMULADOS.md           # 🖼️ Visualizações em texto
│
├── 📊 Dashboard SQL (Supabase)
│   └── supabase/
│       └── dashboard_queries.sql          # 🔍 Todas as queries de análise
│
├── 🐍 Scripts de Monitoramento
│   └── scripts/
│       ├── monitorar_sistema.py          # 🤖 Script principal Python
│       ├── executar_monitor.bat          # 🪟 Wrapper Windows (Batch)
│       ├── executar_monitor.ps1          # 💻 Wrapper PowerShell
│       ├── criar_tarefa_monitor.bat      # ⏰ Criar agendamento automático
│       ├── tarefa_monitor.xml            # 📋 Template Task Scheduler
│       ├── status_sistema.json           # 📊 Status atual (gerado)
│       └── monitoramento.log             # 📝 Log histórico (gerado)
│
├── 🌐 Dashboard Web
│   └── web/
│       ├── dashboard.html                # 🎨 Interface web completa
│       └── README.md                     # 📘 Instruções do dashboard
│
└── 📚 Documentação Geral (já existentes)
    ├── COMECE_AQUI.md
    ├── GUIA_MVP_5MIN.md
    ├── QUICKSTART.md
    └── SECURITY_LGPD.md
```

---

## 🚀 Quick Start (3 passos)

### 1. Dashboard Web (mais rápido)
```bash
# Abra no navegador:
C:\Users\Lion\Desktop\FFGYM\web\dashboard.html

# Configure credenciais Supabase na primeira vez
# Pronto! Acompanhe métricas em tempo real
```

### 2. Monitoramento Automático
```bash
# Execute uma vez:
cd C:\Users\Lion\Desktop\FFGYM\scripts
python monitorar_sistema.py

# Configure agendamento (como Admin):
criar_tarefa_monitor.bat
```

### 3. Queries SQL
```bash
# Acesse Supabase SQL Editor:
https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj/sql/new

# Copie queries de:
C:\Users\Lion\Desktop\FFGYM\supabase\dashboard_queries.sql
```

---

## 📖 Guias por Tipo de Usuário

### 👨‍💼 Gestor/Administrador
**O que fazer:**
1. ✅ Abrir dashboard web diariamente: `web/dashboard.html`
2. ✅ Verificar métricas principais (cards no topo)
3. ✅ Revisar gráfico de envios (últimos 7 dias)
4. ✅ Conferir se há alertas críticos

**Arquivos importantes:**
- `web/dashboard.html` - Visualização principal
- `QUICK_REFERENCE_MONITORAMENTO.md` - Comandos rápidos

### 👨‍💻 Desenvolvedor/Técnico
**O que fazer:**
1. ✅ Executar `monitorar_sistema.py` manualmente
2. ✅ Revisar `status_sistema.json` e `monitoramento.log`
3. ✅ Executar queries SQL personalizadas
4. ✅ Investigar erros em `whatsapp_envios`

**Arquivos importantes:**
- `scripts/monitorar_sistema.py` - Código fonte
- `supabase/dashboard_queries.sql` - Queries prontas
- `GUIA_MONITORAMENTO.md` - Documentação completa

### 🔧 DevOps/Infraestrutura
**O que fazer:**
1. ✅ Configurar Task Scheduler para monitoramento
2. ✅ Configurar alertas baseados em exit codes
3. ✅ Monitorar logs de sistema
4. ✅ Configurar backups de `status_sistema.json`

**Arquivos importantes:**
- `scripts/criar_tarefa_monitor.bat` - Automação
- `scripts/tarefa_monitor.xml` - Template agendamento
- `scripts/executar_monitor.ps1` - PowerShell

---

## 🎯 Casos de Uso Comuns

### 1. "Quero ver como está o sistema AGORA"
```bash
# Opção 1: Dashboard web (visual)
Abra: C:\Users\Lion\Desktop\FFGYM\web\dashboard.html

# Opção 2: Script Python (terminal)
cd C:\Users\Lion\Desktop\FFGYM\scripts
python monitorar_sistema.py

# Opção 3: Arquivo JSON (programático)
# Leia: scripts/status_sistema.json
```

### 2. "Quero analisar performance da última semana"
```bash
# Opção 1: Dashboard web (visual)
# Veja gráfico "Envios por Dia"

# Opção 2: SQL Query
# Execute query "Taxa de Sucesso - Últimos 7 Dias"
# Em: supabase/dashboard_queries.sql (linha ~30)
```

### 3. "Quero configurar monitoramento automático"
```bash
# Windows (como Administrador):
cd C:\Users\Lion\Desktop\FFGYM\scripts
criar_tarefa_monitor.bat

# Verificar tarefa criada:
schtasks /query /tn "FFGYM-Monitoramento-Sistema"
```

### 4. "Sistema está com muitos erros, como investigar?"
```bash
# Passo 1: Ver últimos erros
# Execute query "Top 10 Erros Mais Comuns"
# Em: supabase/dashboard_queries.sql (linha ~88)

# Passo 2: Ver leads problemáticos
# Execute query "Leads com Múltiplas Falhas"
# Em: supabase/dashboard_queries.sql (linha ~113)

# Passo 3: Verificar WAHA
curl https://your-railway-url.up.railway.app/api/sessions/default
```

### 5. "Quero gerar relatório mensal"
```bash
# Execute query "Resumo Executivo (Para Relatórios)"
# Em: supabase/dashboard_queries.sql (linha ~227)

# Resultado em JSON pronto para copiar/colar
```

---

## 🔔 Sistema de Alertas

### Onde ver alertas?

| Local | Tipo | Quando Usar |
|-------|------|-------------|
| `status_sistema.json` | JSON | Programaticamente |
| `monitoramento.log` | Texto | Histórico detalhado |
| Dashboard web | Visual | Acompanhamento diário |
| Console `monitorar_sistema.py` | Tempo real | Debug/troubleshooting |

### Tipos de alertas:

| Severidade | Descrição | Ação |
|------------|-----------|------|
| 🔴 CRÍTICO | Componente falhou | Ação imediata |
| 🟡 AVISO | Métrica fora do ideal | Investigar em breve |
| 🟢 OK | Tudo operacional | Nenhuma ação |

---

## 📊 Queries SQL Mais Usadas

### Top 5 Queries (ordem de utilidade):

1. **Visão Geral do Sistema** (linha 12)
   - Use para: Snapshot rápido de todas métricas
   - Frequência: Diária

2. **Taxa de Sucesso - Últimos 7 Dias** (linha 30)
   - Use para: Análise de tendências
   - Frequência: Semanal

3. **Últimos 50 Envios** (linha 169)
   - Use para: Debug de problemas recentes
   - Frequência: Quando há erros

4. **Top 10 Erros Mais Comuns** (linha 88)
   - Use para: Identificar padrões de falha
   - Frequência: Quando taxa erro > 10%

5. **Saúde do Sistema - Alertas** (linha 189)
   - Use para: Detecção automática de problemas
   - Frequência: Automatizar via script

**Localização:** `C:\Users\Lion\Desktop\FFGYM\supabase\dashboard_queries.sql`

---

## 🛠️ Troubleshooting Rápido

### Problema: Dashboard web não carrega

**Arquivo de ajuda:** `web/README.md` (seção Troubleshooting)

**Solução rápida:**
```javascript
// Console navegador (F12)
localStorage.clear();
location.reload();
```

### Problema: Script Python falha

**Arquivo de ajuda:** `GUIA_MONITORAMENTO.md` (seção Troubleshooting)

**Solução rápida:**
```bash
pip install -r scripts/requirements.txt
```

### Problema: Queries SQL lentas

**Arquivo de ajuda:** `supabase/dashboard_queries.sql` (linha 214)

**Solução rápida:**
```sql
-- Verificar índices
SELECT * FROM pg_stat_user_indexes
WHERE schemaname = 'public';
```

---

## 📞 Recursos de Suporte

### Documentação

| Arquivo | Para que serve | Quando usar |
|---------|----------------|-------------|
| `GUIA_MONITORAMENTO.md` | Guia completo | Primeira leitura, referência detalhada |
| `QUICK_REFERENCE_MONITORAMENTO.md` | Comandos rápidos | Consulta diária, cheat sheet |
| `web/README.md` | Dashboard web | Configurar/usar dashboard web |
| `SCREENSHOTS_SIMULADOS.md` | Visualizações | Ver exemplos de uso |
| Este arquivo | Navegação | Encontrar arquivos/recursos |

### Links Externos

- **Supabase Dashboard:** https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj
- **Supabase SQL Editor:** https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj/sql/new
- **Chart.js Docs:** https://www.chartjs.org/docs/
- **Supabase Status:** https://status.supabase.com

### Comandos Úteis

```bash
# Ver todos arquivos de monitoramento
dir C:\Users\Lion\Desktop\FFGYM\*monit*.* /s

# Verificar última execução
type C:\Users\Lion\Desktop\FFGYM\scripts\monitoramento.log | findstr /C:"[INFO]" | more

# Verificar status atual
type C:\Users\Lion\Desktop\FFGYM\scripts\status_sistema.json

# Abrir dashboard
start C:\Users\Lion\Desktop\FFGYM\web\dashboard.html
```

---

## 🎓 Aprendizado Progressivo

### Nível 1: Iniciante (Semana 1)
- [ ] Abrir dashboard web
- [ ] Executar `monitorar_sistema.py` manualmente
- [ ] Executar 1-2 queries SQL simples

**Arquivos foco:**
- `web/dashboard.html`
- `QUICK_REFERENCE_MONITORAMENTO.md`

### Nível 2: Intermediário (Semana 2-4)
- [ ] Configurar Task Scheduler
- [ ] Interpretar alertas em `status_sistema.json`
- [ ] Executar queries SQL complexas
- [ ] Customizar thresholds de alerta

**Arquivos foco:**
- `scripts/monitorar_sistema.py`
- `supabase/dashboard_queries.sql`
- `GUIA_MONITORAMENTO.md`

### Nível 3: Avançado (Mês 2+)
- [ ] Criar queries SQL personalizadas
- [ ] Modificar script Python (adicionar métricas)
- [ ] Integrar com sistemas de alerta externos
- [ ] Criar dashboards customizados

**Arquivos foco:**
- Código-fonte Python
- Views materializadas no Supabase
- Integração com APIs externas

---

## ✅ Checklist de Implementação

### Setup Inicial
- [ ] 1. Abrir `web/dashboard.html`
- [ ] 2. Configurar credenciais Supabase
- [ ] 3. Verificar métricas carregam
- [ ] 4. Executar `python monitorar_sistema.py`
- [ ] 5. Verificar `status_sistema.json` criado
- [ ] 6. Executar 1 query SQL no Supabase

### Automação (Opcional)
- [ ] 7. Executar `criar_tarefa_monitor.bat` (como Admin)
- [ ] 8. Verificar tarefa aparece no Task Scheduler
- [ ] 9. Testar execução manual da tarefa
- [ ] 10. Aguardar 5min e verificar `monitoramento.log`

### Validação
- [ ] 11. Dashboard mostra dados reais
- [ ] 12. Gráfico de envios funciona
- [ ] 13. Tabela de últimos envios atualiza
- [ ] 14. Alertas aparecem quando há problemas
- [ ] 15. Logs registram execuções

---

## 🔄 Manutenção Regular

### Diariamente
- ✅ Abrir dashboard web
- ✅ Verificar cards de métricas
- ✅ Revisar se há alertas críticos

### Semanalmente
- ✅ Executar query "Taxa de Sucesso - 7 Dias"
- ✅ Revisar `monitoramento.log` (últimas 100 linhas)
- ✅ Verificar espaço em disco

### Mensalmente
- ✅ Executar query "Resumo Executivo"
- ✅ Exportar relatório do dashboard
- ✅ Revisar e ajustar thresholds de alerta
- ✅ Limpar logs antigos (> 90 dias)

---

## 📝 Notas Finais

### Arquivos gerados automaticamente (não commitar):
- `scripts/status_sistema.json`
- `scripts/monitoramento.log`

### Arquivos seguros para commitar:
- Toda documentação (`.md`)
- Scripts Python (`.py`)
- Queries SQL (`.sql`)
- Dashboard HTML (`.html`)
- Templates (`.xml`, `.bat`, `.ps1`)

### Customização recomendada:
1. Ajustar thresholds em `monitorar_sistema.py`:
   - `TAXA_ERRO_CRITICA`
   - `LEADS_PENDENTES_ALERTA`
   - `TEMPO_SEM_ENVIO_HORAS`

2. Adicionar queries personalizadas em `dashboard_queries.sql`

3. Customizar cores no dashboard: `web/dashboard.html` (variáveis CSS)

---

**Versão do Sistema:** 1.0
**Data de Criação:** 2025-10-05
**Última Atualização:** 2025-10-05

**Desenvolvido para:** Sistema FFGYM de Reativação WhatsApp
**Compatível com:** Windows 10/11, Python 3.8+, Supabase, WAHA

---

**Dúvidas?** Consulte `GUIA_MONITORAMENTO.md` para documentação completa.
