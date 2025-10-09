# Quick Reference - Monitoramento FFGYM

Referência rápida de comandos e queries mais utilizados.

## 🚀 Comandos Principais

### Dashboard Web
```bash
# Abrir dashboard
C:\Users\Lion\Desktop\FFGYM\web\dashboard.html

# Ou servir via HTTP
cd C:\Users\Lion\Desktop\FFGYM\web
python -m http.server 8080
# Acesse: http://localhost:8080/dashboard.html
```

### Monitoramento Automático
```bash
# Executar monitoramento manual (Windows)
cd C:\Users\Lion\Desktop\FFGYM\scripts
executar_monitor.bat

# PowerShell
.\executar_monitor.ps1

# Python direto
python monitorar_sistema.py
```

### Criar Tarefa Agendada
```bash
# Windows (como Administrador)
cd C:\Users\Lion\Desktop\FFGYM\scripts
criar_tarefa_monitor.bat

# Ou importar XML
schtasks /create /xml tarefa_monitor.xml /tn "FFGYM-Monitoramento"
```

## 📊 Top 5 Queries SQL

### 1. Visão Geral Rápida
```sql
SELECT
    (SELECT COUNT(*) FROM leads) as total_leads,
    (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = true) as ativados,
    (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = false AND consentido = true) as pendentes,
    (SELECT COUNT(*) FROM whatsapp_envios WHERE DATE(enviado_em) = CURRENT_DATE) as envios_hoje;
```

### 2. Taxa de Sucesso Hoje
```sql
SELECT
    COUNT(*) as total,
    COUNT(*) FILTER (WHERE status_envio = 'sucesso') as sucessos,
    ROUND(COUNT(*) FILTER (WHERE status_envio = 'sucesso') * 100.0 / COUNT(*), 2) as taxa_sucesso_pct
FROM whatsapp_envios
WHERE DATE(enviado_em) = CURRENT_DATE;
```

### 3. Últimos 10 Envios
```sql
SELECT
    e.enviado_em,
    l.nome,
    l.telefone,
    e.status_envio,
    e.codigo_erro
FROM whatsapp_envios e
INNER JOIN leads l ON l.id = e.lead_id
ORDER BY e.enviado_em DESC
LIMIT 10;
```

### 4. Erros Mais Comuns
```sql
SELECT
    codigo_erro,
    COUNT(*) as total,
    MAX(enviado_em) as ultima_ocorrencia
FROM whatsapp_envios
WHERE status_envio = 'falha'
GROUP BY codigo_erro
ORDER BY total DESC
LIMIT 5;
```

### 5. Leads Problemáticos (múltiplas falhas)
```sql
SELECT
    l.nome,
    l.telefone,
    COUNT(e.id) as total_falhas,
    MAX(e.enviado_em) as ultima_tentativa
FROM leads l
INNER JOIN whatsapp_envios e ON e.lead_id = l.id
WHERE e.status_envio = 'falha'
GROUP BY l.id, l.nome, l.telefone
HAVING COUNT(e.id) >= 2
ORDER BY total_falhas DESC
LIMIT 10;
```

## 🔔 Alertas Comuns

### Taxa de erro > 20%
```bash
# 1. Ver erros recentes
# (Execute no Supabase SQL Editor - Query #4 acima)

# 2. Verificar WAHA
curl https://your-railway-url.up.railway.app/api/sessions/default

# 3. Reiniciar WAHA se necessário
# Railway Dashboard > Restart
```

### WAHA offline
```bash
# Testar health
curl https://your-railway-url.up.railway.app/health

# Verificar sessão
curl https://your-railway-url.up.railway.app/api/sessions

# Ver logs Railway
# Railway Dashboard > View Logs
```

### Nenhum envio hoje
```bash
# Executar script manualmente
cd C:\Users\Lion\Desktop\FFGYM\scripts
python enviar_diario.py

# Verificar tarefa agendada
schtasks /query /tn "FFGYM-Envio-Diario"
```

## 📈 Métricas Importantes

| Métrica | Como Calcular | Meta |
|---------|---------------|------|
| Taxa de Ativação | `ativados / total_leads * 100` | > 30% |
| Taxa de Sucesso | `sucessos / total_envios * 100` | > 90% |
| Taxa de Opt-out | `opt_outs / ativados * 100` | < 5% |
| Leads Pendentes | Contador direto | < 100 |

## 🛠️ Troubleshooting Rápido

### Dashboard não carrega
1. Verificar credenciais (URL + chave anon)
2. Limpar cache: `localStorage.clear()` (F12 Console)
3. Verificar Supabase online

### Script Python falha
1. `pip install -r requirements.txt`
2. Verificar `.env` configurado
3. Testar conexão Supabase

### Queries lentas
1. Verificar índices existem
2. Adicionar `LIMIT` nas queries
3. Considerar materialized views

## 📁 Arquivos Principais

```
C:\Users\Lion\Desktop\FFGYM\
├── supabase/
│   └── dashboard_queries.sql      # Todas as queries
├── scripts/
│   ├── monitorar_sistema.py       # Script de monitoramento
│   ├── executar_monitor.bat       # Wrapper Windows
│   ├── executar_monitor.ps1       # Wrapper PowerShell
│   ├── status_sistema.json        # Status atual (gerado)
│   └── monitoramento.log          # Logs históricos (gerado)
├── web/
│   ├── dashboard.html             # Dashboard web
│   └── README.md                  # Instruções dashboard
├── GUIA_MONITORAMENTO.md          # Documentação completa
└── QUICK_REFERENCE_MONITORAMENTO.md  # Este arquivo
```

## 🔗 Links Rápidos

- **Supabase Dashboard**: https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj
- **Supabase SQL Editor**: https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj/sql/new
- **Supabase API Settings**: https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj/settings/api
- **Railway Dashboard**: (configure seu link)

## ⏱️ Checklist Diário (2 minutos)

1. ✅ Abrir dashboard web
2. ✅ Verificar "Envios Hoje" > 0
3. ✅ Verificar taxa sucesso > 90%
4. ✅ Checar alertas em `status_sistema.json`
5. ✅ Se problemas, investigar logs

## 🚨 Códigos de Saída (monitorar_sistema.py)

- `0` = OK (Sistema saudável)
- `1` = CRÍTICO (Componente falhou)
- `2` = AVISO (Sistema operacional com alertas)

## 📞 Ações de Emergência

### Sistema totalmente offline
```bash
# 1. Verificar Supabase
curl https://eiqzckhcmmfyddruaxdj.supabase.co

# 2. Verificar WAHA
curl https://your-railway-url.up.railway.app/health

# 3. Reiniciar tudo
# Railway: Restart
# Scripts: Executar manualmente
```

### Muitos erros (> 50%)
```bash
# Parar envios temporariamente
# Deletar tarefa agendada:
schtasks /delete /tn "FFGYM-Envio-Diario" /f

# Investigar causa raiz
# Verificar logs WAHA
# Testar manualmente com 1 lead

# Reativar quando resolvido
# Recriar tarefa agendada
```

---

**Dica:** Adicione este arquivo aos favoritos para acesso rápido!

**Versão:** 1.0
**Última atualização:** 2025-10-05
