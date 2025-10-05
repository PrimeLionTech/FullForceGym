# Índice - Automação Windows FFGYM

## 📦 Arquivos Criados

Total: **10 arquivos** em `C:\Users\Lion\Desktop\FFGYM\ops\windows\`

---

## 🔧 Scripts de Instalação e Configuração

### 1. **instalar_automacao.bat**
- **Tipo:** Batch Script (CMD)
- **Uso:** Executar UMA VEZ como Administrador
- **Função:** Script mestre que:
  - ✅ Verifica Python e dependências
  - ✅ Valida arquivo .env
  - ✅ Testa conectividade Supabase/WAHA
  - ✅ Cria tarefas agendadas no Task Scheduler
  - ✅ Configura watchdog e backup automático
  - ✅ Cria diretórios de logs e backups

**Como usar:**
```cmd
# Executar como Admin
instalar_automacao.bat
```

---

### 2. **agendar_envio_diario.ps1**
- **Tipo:** PowerShell Script
- **Uso:** Alternativa programática ao XML (opcional)
- **Função:** Cria tarefa agendada via PowerShell API
  - Configura envio diário às 09:00 (dias úteis)
  - Retry em caso de falha (3x, intervalo 5min)
  - Permite customização de horário

**Como usar:**
```powershell
# Executar como Admin
powershell -ExecutionPolicy Bypass -File agendar_envio_diario.ps1

# Customizar horário
powershell -ExecutionPolicy Bypass -File agendar_envio_diario.ps1 -ExecutionTime "10:00"
```

---

### 3. **tarefa_envio_diario.xml**
- **Tipo:** XML Template (Task Scheduler)
- **Uso:** Importado automaticamente por `instalar_automacao.bat`
- **Função:** Define configuração da tarefa agendada
  - Horário: 09:00 (Seg-Sex)
  - Retry: 3 tentativas com intervalo de 5min
  - Timeout: 1 hora
  - Executa: `executar_com_log.bat`

**Importação manual:**
```powershell
schtasks /Create /TN "FFGYM\EnvioDiarioWhatsApp" /XML "tarefa_envio_diario.xml" /F
```

---

## 📝 Scripts de Execução

### 4. **executar_com_log.bat**
- **Tipo:** Batch Script (CMD)
- **Uso:** Wrapper executado pelo Task Scheduler
- **Função:**
  - Executa `enviar_diario.py`
  - Captura stdout/stderr
  - Salva log com timestamp em `C:\Users\Lion\Desktop\FFGYM\logs\`
  - Limpa logs antigos (>30 dias)

**Logs gerados:**
```
C:\Users\Lion\Desktop\FFGYM\logs\envio_YYYYMMDD_HHMMSS.log
```

**Execução manual:**
```cmd
cd C:\Users\Lion\Desktop\FFGYM\ops\windows
executar_com_log.bat
```

---

## 📊 Scripts de Monitoramento

### 5. **verificar_status.ps1**
- **Tipo:** PowerShell Script
- **Uso:** Execução manual para diagnóstico
- **Função:** Verifica:
  - ✅ Tarefas agendadas (estado, próxima execução)
  - ✅ Python e dependências
  - ✅ Arquivo .env
  - ✅ Conectividade WAHA
  - ✅ Conectividade Supabase
  - ✅ Logs recentes (com detecção de erros)
  - ✅ Backups recentes

**Como usar:**
```powershell
# Status básico
.\verificar_status.ps1

# Status detalhado
.\verificar_status.ps1 -Detailed

# Status detalhado + conteúdo dos logs
.\verificar_status.ps1 -Detailed -ShowLogs
```

---

### 6. **watchdog.ps1**
- **Tipo:** PowerShell Script
- **Uso:** Executado automaticamente A CADA HORA pelo Task Scheduler
- **Função:** Monitoramento contínuo:
  - 🔍 Verifica saúde do WAHA
  - 🔍 Verifica conectividade Supabase
  - 🔍 Detecta erros em logs recentes
  - 🔍 Monitora espaço em disco
  - 🔍 Limpa logs antigos (>30 dias)
  - 📧 Envia alertas por email (se configurado)

**Log gerado:**
```
C:\Users\Lion\Desktop\FFGYM\logs\watchdog.log
```

**Execução manual:**
```powershell
.\watchdog.ps1

# Com alertas por email (configurar variáveis no script)
.\watchdog.ps1 -EmailTo "seu-email@gmail.com" -SmtpServer "smtp.gmail.com"
```

---

## 💾 Scripts de Backup

### 7. **backup_diario.ps1**
- **Tipo:** PowerShell Script
- **Uso:** Executado automaticamente ÀS 23:00 pelo Task Scheduler
- **Função:** Backup completo:
  - 📄 Arquivo .env (sanitizado - sem senhas)
  - 📄 Scripts Python (`/scripts`)
  - 📄 Schema Supabase (`schema.sql`)
  - 📄 Dados exportados (CSV): leads, envios
  - 📄 Últimos 3 logs de envio
  - 🗜️ Compacta tudo em ZIP
  - 🧹 Remove backups antigos (>7 dias)

**Destino dos backups:**
```
C:\Backups\FFGYM\backup_YYYYMMDD_HHMMSS.zip
```

**Execução manual:**
```powershell
.\backup_diario.ps1

# Customizar retenção (manter 14 dias)
.\backup_diario.ps1 -RetentionDays 14
```

---

## ✅ Scripts de Teste

### 8. **testar_instalacao.ps1**
- **Tipo:** PowerShell Script
- **Uso:** Executar APÓS instalação para validar
- **Função:** Testa automaticamente:
  - ✅ Python instalado e funcional
  - ✅ Dependências Python (supabase, requests, etc.)
  - ✅ Estrutura de diretórios
  - ✅ Arquivo .env configurado
  - ✅ Scripts de automação presentes
  - ✅ Tarefas agendadas criadas
  - ✅ Conectividade WAHA
  - ✅ Conectividade Supabase
  - ✅ Watchdog funcional (teste completo)
  - ✅ Sintaxe do script de envio

**Como usar:**
```powershell
# Teste rápido (sem executar tarefas)
.\testar_instalacao.ps1 -Quick

# Teste completo (recomendado)
.\testar_instalacao.ps1
```

**Saída esperada:**
```
Total de testes: 10
  Passou: 10
  Falhou: 0
  Erro: 0

RESULTADO: INSTALACAO COMPLETA E FUNCIONAL!
```

---

## 📚 Documentação

### 9. **README_INSTALACAO.md**
- **Tipo:** Documentação completa
- **Conteúdo:**
  - 📋 Visão geral do sistema
  - 📋 Instalação passo-a-passo (automática e manual)
  - 📋 Verificação da instalação
  - 📋 Configuração das tarefas agendadas
  - 📋 Comandos úteis (PowerShell e CMD)
  - 📋 Troubleshooting detalhado
  - 📋 Manutenção e monitoramento
  - 📋 Desinstalação
  - 📋 Checklist de instalação

**Seções principais:**
- Pré-requisitos
- Método 1: Instalação Automática
- Método 2: Instalação Manual
- Verificação da Instalação
- Configuração das Tarefas Agendadas
- Comandos Úteis
- Troubleshooting
- Manutenção
- Desinstalação

---

### 10. **GUIA_RAPIDO.md**
- **Tipo:** Referência rápida (cheat sheet)
- **Conteúdo:**
  - ⚡ Instalação em 3 passos
  - ⚡ Comandos essenciais
  - ⚡ Estrutura de arquivos
  - ⚡ Tarefas agendadas (resumo)
  - ⚡ Troubleshooting rápido
  - ⚡ Monitoramento diário
  - ⚡ Comandos de emergência
  - ⚡ Checklist diário

**Ideal para:**
- Consulta rápida
- Operação do dia-a-dia
- Resolução rápida de problemas

---

## 🚀 Fluxo de Uso

### Instalação Inicial

```mermaid
graph TD
    A[Configurar .env] --> B[Executar instalar_automacao.bat]
    B --> C[Executar testar_instalacao.ps1]
    C --> D{Tudo OK?}
    D -->|Sim| E[Sistema pronto!]
    D -->|Não| F[Revisar README_INSTALACAO.md]
```

### Operação Diária

```
09:00 - Task Scheduler executa EnvioDiarioWhatsApp
         └─> executar_com_log.bat
              └─> enviar_diario.py
                   └─> Log: envio_YYYYMMDD_HHMMSS.log

A cada hora - Task Scheduler executa Watchdog
               └─> watchdog.ps1
                    └─> Monitora WAHA, Supabase, logs

23:00 - Task Scheduler executa BackupDiario
         └─> backup_diario.ps1
              └─> Backup: backup_YYYYMMDD_HHMMSS.zip
```

---

## 📂 Estrutura Completa

```
C:\Users\Lion\Desktop\FFGYM\
│
├── scripts\                           # Scripts Python principais
│   ├── enviar_diario.py              # ⭐ Script de envio
│   ├── processar_inativos.py         # Processamento de Excel
│   └── requirements.txt              # Dependências Python
│
├── ops\
│   ├── .env                          # ⚙️ Configurações (criar manualmente)
│   └── windows\                      # 🪟 Automação Windows
│       ├── instalar_automacao.bat    # 🔧 Instalador mestre
│       ├── executar_com_log.bat      # 📝 Wrapper de envio
│       ├── agendar_envio_diario.ps1  # ⏰ Config Task Scheduler
│       ├── verificar_status.ps1      # 📊 Status do sistema
│       ├── watchdog.ps1              # 👁️ Monitor automático
│       ├── backup_diario.ps1         # 💾 Backup automático
│       ├── tarefa_envio_diario.xml   # 📄 Template Task Scheduler
│       ├── testar_instalacao.ps1     # ✅ Teste de validação
│       ├── README_INSTALACAO.md      # 📚 Documentação completa
│       ├── GUIA_RAPIDO.md            # ⚡ Referência rápida
│       └── INDEX.md                  # 📋 Este arquivo
│
├── logs\                             # 📁 Logs automáticos
│   ├── envio_*.log                   # Logs de envio
│   └── watchdog.log                  # Log de monitoramento
│
└── supabase\
    └── schema.sql                    # Schema do banco

C:\Backups\FFGYM\                     # 💾 Backups automáticos
└── backup_*.zip                      # Backups compactados
```

---

## 🎯 Início Rápido

### Para Instalação

1. **Leia:** `GUIA_RAPIDO.md` (2 minutos)
2. **Execute:** `instalar_automacao.bat` como Admin (5 minutos)
3. **Teste:** `testar_instalacao.ps1` (2 minutos)
4. **Confirme:** `verificar_status.ps1` (1 minuto)

**Total: ~10 minutos**

### Para Operação Diária

1. **Consulte:** `GUIA_RAPIDO.md` para comandos essenciais
2. **Monitore:** Execute `verificar_status.ps1` semanalmente
3. **Logs:** Verifique `C:\Users\Lion\Desktop\FFGYM\logs\` diariamente

### Para Troubleshooting

1. **Problema rápido:** `GUIA_RAPIDO.md` > Troubleshooting Rápido
2. **Problema complexo:** `README_INSTALACAO.md` > Troubleshooting

---

## 📞 Suporte

### Ordem de Consulta

1. `GUIA_RAPIDO.md` - Para problemas simples e comandos comuns
2. `README_INSTALACAO.md` - Para instalação e troubleshooting detalhado
3. `INDEX.md` (este arquivo) - Para entender estrutura geral
4. Executar `testar_instalacao.ps1` - Para diagnóstico automatizado

---

## ✨ Destaques

### Automação Completa
- ✅ Envio diário automatizado (Task Scheduler)
- ✅ Monitoramento contínuo (Watchdog)
- ✅ Backup automático (diário às 23:00)
- ✅ Limpeza automática de logs antigos
- ✅ Retry automático em caso de falha

### Logging Robusto
- ✅ Logs timestamped para cada execução
- ✅ Captura de stdout e stderr
- ✅ Detecção automática de erros
- ✅ Retenção automática (30 dias)

### Monitoramento Proativo
- ✅ Verificação de conectividade (WAHA, Supabase)
- ✅ Detecção de erros em logs
- ✅ Monitoramento de espaço em disco
- ✅ Alertas por email (opcional)

### Backup Inteligente
- ✅ Backup completo (dados, configs, scripts)
- ✅ Compactação automática (ZIP)
- ✅ Retenção configurável (padrão: 7 dias)
- ✅ Sanitização de credenciais

### Facilidade de Uso
- ✅ Instalação com 1 comando
- ✅ Teste automatizado completo
- ✅ Verificação de status visual
- ✅ Documentação abrangente

---

**Versão:** 1.0
**Data:** 2025-10-05
**Compatibilidade:** Windows 10/11
**Python:** 3.8+
