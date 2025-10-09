# Guia de Instalação - Automação Windows FFGYM

## Visão Geral

Este guia fornece instruções passo-a-passo para instalar e configurar a automação completa do sistema FFGYM de reativação de alunos via WhatsApp no Windows.

## Arquivos do Sistema

### Scripts de Automação

| Arquivo | Descrição | Uso |
|---------|-----------|-----|
| `instalar_automacao.bat` | Script mestre de instalação | Executar como Admin uma vez |
| `executar_com_log.bat` | Wrapper que executa envio com logging | Usado pelo Task Scheduler |
| `agendar_envio_diario.ps1` | Configura Task Scheduler programaticamente | Alternativa ao XML |
| `verificar_status.ps1` | Verifica saúde do sistema | Executar manualmente |
| `watchdog.ps1` | Monitor automático (roda a cada hora) | Executado pelo Task Scheduler |
| `backup_diario.ps1` | Backup automático (roda às 23:00) | Executado pelo Task Scheduler |
| `tarefa_envio_diario.xml` | Template XML do Task Scheduler | Importado automaticamente |

### Estrutura de Diretórios

```
C:\Users\Lion\Desktop\FFGYM\
├── scripts\                    # Scripts Python principais
│   ├── enviar_diario.py       # Script de envio
│   ├── processar_inativos.py  # Processamento de Excel
│   └── requirements.txt       # Dependências Python
├── ops\
│   ├── .env                   # Configurações (criar manualmente)
│   └── windows\               # Scripts de automação Windows
│       ├── instalar_automacao.bat
│       ├── executar_com_log.bat
│       ├── agendar_envio_diario.ps1
│       ├── verificar_status.ps1
│       ├── watchdog.ps1
│       ├── backup_diario.ps1
│       └── tarefa_envio_diario.xml
├── logs\                      # Logs automáticos
└── supabase\
    └── schema.sql             # Schema do banco de dados

C:\Backups\FFGYM\              # Backups automáticos (criado automaticamente)
```

---

## Instalação Passo-a-Passo

### Pré-requisitos

1. **Python 3.8+** instalado
   - Download: https://www.python.org/downloads/
   - ✅ Marque "Add Python to PATH" durante instalação

2. **Permissões de Administrador** no Windows

3. **Arquivo .env configurado**
   - Copie `ops/.env.sample` para `ops/.env`
   - Preencha as variáveis:
     ```bash
     SUPABASE_URL=https://eiqzckhcmmfyddruaxdj.supabase.co
     SUPABASE_SERVICE_ROLE=eyJhbGc...
     WAHA_BASE_URL=https://your-app.up.railway.app
     WAHA_SESSION=default
     LIMITE_DIARIO=30
     ```

### Método 1: Instalação Automática (Recomendado)

1. **Abra PowerShell como Administrador**
   - Pressione `Win + X` → "Windows PowerShell (Admin)"

2. **Navegue até o diretório do projeto**
   ```powershell
   cd C:\Users\Lion\Desktop\FFGYM\ops\windows
   ```

3. **Execute o instalador mestre**
   ```cmd
   instalar_automacao.bat
   ```

4. **Aguarde a conclusão**
   - O script irá:
     - ✅ Verificar Python e dependências
     - ✅ Validar arquivo .env
     - ✅ Testar conectividade Supabase/WAHA
     - ✅ Criar tarefas agendadas
     - ✅ Configurar watchdog e backup
     - ✅ Criar diretórios de logs e backups

5. **Verifique a instalação**
   ```powershell
   powershell -ExecutionPolicy Bypass -File verificar_status.ps1
   ```

### Método 2: Instalação Manual

Se preferir configurar manualmente:

1. **Instalar dependências Python**
   ```cmd
   cd C:\Users\Lion\Desktop\FFGYM\scripts
   pip install -r requirements.txt
   ```

2. **Criar diretórios**
   ```cmd
   mkdir C:\Users\Lion\Desktop\FFGYM\logs
   mkdir C:\Backups\FFGYM
   ```

3. **Configurar Task Scheduler via PowerShell**
   ```powershell
   cd C:\Users\Lion\Desktop\FFGYM\ops\windows
   powershell -ExecutionPolicy Bypass -File agendar_envio_diario.ps1
   ```

4. **Configurar Watchdog**
   ```cmd
   schtasks /Create /TN "FFGYM\Watchdog" /SC HOURLY /TR "powershell.exe -ExecutionPolicy Bypass -File C:\Users\Lion\Desktop\FFGYM\ops\windows\watchdog.ps1" /RU SYSTEM /F
   ```

5. **Configurar Backup**
   ```cmd
   schtasks /Create /TN "FFGYM\BackupDiario" /SC DAILY /ST 23:00 /TR "powershell.exe -ExecutionPolicy Bypass -File C:\Users\Lion\Desktop\FFGYM\ops\windows\backup_diario.ps1" /RU SYSTEM /F
   ```

---

## Verificação da Instalação

### 1. Verificar Tarefas Agendadas

```powershell
# Listar todas as tarefas FFGYM
schtasks /Query /TN "FFGYM\*"

# Verificar tarefa específica
Get-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp" | Format-List *
```

**Saída esperada:**
```
TaskName: FFGYM\EnvioDiarioWhatsApp
State: Ready
NextRunTime: 2025-10-06 09:00:00
```

### 2. Executar Teste Manual

```powershell
# Testar envio imediatamente (sem esperar horário agendado)
Start-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Aguardar 30 segundos e verificar status
Start-Sleep -Seconds 30
Get-ScheduledTaskInfo -TaskName "FFGYM\EnvioDiarioWhatsApp"
```

### 3. Verificar Logs

```powershell
# Ver último log criado
Get-ChildItem C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log | Sort-Object LastWriteTime -Descending | Select-Object -First 1 | Get-Content -Tail 20
```

**Exemplo de log bem-sucedido:**
```
============================================================
 FFGYM - Envio Diario WhatsApp
 Data/Hora: 2025-10-05_09-00-00
============================================================

[INFO] Iniciando envio_diario.py...

Conectando ao Supabase...
[OK] Conectado ao Supabase

Buscando leads para ativar...
[INFO] 15 leads encontrados para envio (limite: 30)

Enviando mensagens...
[1/15] Enviando para João Silva (+5565999999999)... OK
[2/15] Enviando para Maria Santos (+5565988888888)... OK
...

============================================================
[SUCESSO] Script executado sem erros
============================================================
```

### 4. Verificar Status Completo

```powershell
cd C:\Users\Lion\Desktop\FFGYM\ops\windows
powershell -ExecutionPolicy Bypass -File verificar_status.ps1 -Detailed
```

**Saída esperada:**
```
============================================================
 FFGYM - Status da Automacao WhatsApp
 Data/Hora: 2025-10-05 10:30:45
============================================================

[1/6] Verificando tarefas agendadas...

[OK] FFGYM\EnvioDiarioWhatsApp - Ready
[OK] FFGYM\Watchdog - Ready
[OK] FFGYM\BackupDiario - Ready

[2/6] Verificando Python...

[OK] Python instalado: Python 3.11.5

[3/6] Verificando configuracao...

[OK] Arquivo .env encontrado

[4/6] Verificando conectividade WAHA...

[OK] WAHA respondendo em https://your-app.up.railway.app

[5/6] Verificando logs recentes...

[OK] Encontrados 3 logs recentes
[OK] Ultimo log sem erros aparentes

[6/6] Verificando backups...

[OK] Encontrados 2 backups recentes
```

---

## Configuração das Tarefas Agendadas

### Tarefa 1: Envio Diário WhatsApp

- **Nome:** `FFGYM\EnvioDiarioWhatsApp`
- **Horário:** 09:00 (dias úteis: Seg-Sex)
- **Script:** `executar_com_log.bat` → `enviar_diario.py`
- **Retry:** 3 tentativas com intervalo de 5min
- **Timeout:** 1 hora
- **Logs:** `C:\Users\Lion\Desktop\FFGYM\logs\envio_YYYYMMDD_HHMMSS.log`

**Gerenciamento:**
```powershell
# Executar agora
Start-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Desabilitar temporariamente
Disable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Reabilitar
Enable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Alterar horário (exemplo: 10:00)
$Trigger = New-ScheduledTaskTrigger -Daily -At "10:00" -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday
Set-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp" -Trigger $Trigger
```

### Tarefa 2: Watchdog (Monitoramento)

- **Nome:** `FFGYM\Watchdog`
- **Horário:** A cada hora
- **Script:** `watchdog.ps1`
- **Função:** Monitora WAHA, Supabase, logs de erro, espaço em disco
- **Logs:** `C:\Users\Lion\Desktop\FFGYM\logs\watchdog.log`

**Configurar alertas por email (opcional):**

Edite `watchdog.ps1` e configure as variáveis:
```powershell
$EmailTo = "seu-email@gmail.com"
$SmtpServer = "smtp.gmail.com"
$SmtpFrom = "ffgym-alerts@gmail.com"
```

**Nota:** Requer configuração de SMTP no servidor.

### Tarefa 3: Backup Diário

- **Nome:** `FFGYM\BackupDiario`
- **Horário:** 23:00 (todos os dias)
- **Script:** `backup_diario.ps1`
- **Função:** Exporta dados Supabase, backup de configs, compacta em ZIP
- **Destino:** `C:\Backups\FFGYM\backup_YYYYMMDD_HHMMSS.zip`
- **Retenção:** 7 dias (backups antigos são removidos automaticamente)

**Conteúdo dos backups:**
- Arquivo `.env` (sanitizado - sem senhas)
- Scripts Python (`/scripts`)
- Schema Supabase (`schema.sql`)
- Dados exportados (CSV): `leads_export.csv`, `whatsapp_envios_export.csv`
- Últimos 3 logs de envio

**Executar backup manualmente:**
```powershell
powershell -ExecutionPolicy Bypass -File C:\Users\Lion\Desktop\FFGYM\ops\windows\backup_diario.ps1
```

---

## Comandos Úteis

### PowerShell (Executar como Admin)

```powershell
# Verificar status completo
cd C:\Users\Lion\Desktop\FFGYM\ops\windows
.\verificar_status.ps1

# Verificar status detalhado com logs
.\verificar_status.ps1 -Detailed -ShowLogs

# Listar todas as tarefas FFGYM
Get-ScheduledTask -TaskPath "\FFGYM\" | Format-Table TaskName, State, NextRunTime

# Ver informações da última execução
Get-ScheduledTaskInfo -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Executar envio manualmente
Start-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Executar watchdog manualmente
.\watchdog.ps1

# Executar backup manualmente
.\backup_diario.ps1

# Ver último log de envio
Get-ChildItem C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log | Sort-Object LastWriteTime -Descending | Select-Object -First 1 | Get-Content

# Ver últimas 20 linhas do último log
Get-ChildItem C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log | Sort-Object LastWriteTime -Descending | Select-Object -First 1 | Get-Content -Tail 20

# Limpar logs antigos (mais de 30 dias)
Get-ChildItem C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-30)} | Remove-Item

# Exportar configuração da tarefa para XML (para backup)
Export-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp" | Out-File C:\Backups\tarefa_backup.xml
```

### CMD / Batch

```cmd
REM Listar tarefas
schtasks /Query /TN "FFGYM\*"

REM Executar tarefa
schtasks /Run /TN "FFGYM\EnvioDiarioWhatsApp"

REM Desabilitar tarefa
schtasks /Change /TN "FFGYM\EnvioDiarioWhatsApp" /DISABLE

REM Habilitar tarefa
schtasks /Change /TN "FFGYM\EnvioDiarioWhatsApp" /ENABLE

REM Remover tarefa
schtasks /Delete /TN "FFGYM\EnvioDiarioWhatsApp" /F

REM Ver último log
dir C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log /O-D
```

---

## Troubleshooting

### Problema: Tarefa não executa no horário agendado

**Possíveis causas:**
1. Computador estava desligado
2. Tarefa está desabilitada
3. Política de execução do PowerShell bloqueada

**Solução:**
```powershell
# Verificar se tarefa está habilitada
Get-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Habilitar se necessário
Enable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Habilitar "Start when available" (executa assim que possível se perdeu o horário)
$Task = Get-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"
$Task.Settings.StartWhenAvailable = $true
Set-ScheduledTask -InputObject $Task
```

### Problema: Script Python falha com "ModuleNotFoundError"

**Solução:**
```cmd
cd C:\Users\Lion\Desktop\FFGYM\scripts
pip install -r requirements.txt
```

### Problema: "Access Denied" ao criar tarefas

**Solução:**
- Execute o PowerShell ou CMD como Administrador
- Clique com botão direito → "Executar como administrador"

### Problema: WAHA não responde no watchdog

**Possíveis causas:**
1. Container Railway está offline
2. Sessão WhatsApp expirou
3. URL configurada incorretamente

**Solução:**
1. Verificar logs do Railway: https://railway.app
2. Verificar QR code para reconectar WhatsApp
3. Testar manualmente: `curl https://your-app.up.railway.app/health`

### Problema: Backup falha ao exportar dados Supabase

**Possíveis causas:**
1. Credenciais inválidas no .env
2. Sem conexão com internet
3. Tabelas não existem no Supabase

**Solução:**
```powershell
# Testar conexão manualmente
cd C:\Users\Lion\Desktop\FFGYM\scripts
python -c "from dotenv import load_dotenv; import os; load_dotenv('../ops/.env'); from supabase import create_client; client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_SERVICE_ROLE')); print(client.table('leads').select('count').execute())"
```

### Problema: Logs excessivos consumindo espaço em disco

**Solução automática:** O watchdog já limpa logs > 30 dias.

**Solução manual:**
```powershell
# Remover logs antigos
Get-ChildItem C:\Users\Lion\Desktop\FFGYM\logs\*.log | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-30)} | Remove-Item -Force

# Ou limpar tudo (cuidado!)
Remove-Item C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log -Force
```

---

## Manutenção

### Atualização do Sistema

1. **Fazer backup antes de atualizar:**
   ```powershell
   Start-ScheduledTask -TaskName "FFGYM\BackupDiario"
   ```

2. **Desabilitar tarefas durante atualização:**
   ```powershell
   Disable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"
   Disable-ScheduledTask -TaskName "FFGYM\Watchdog"
   ```

3. **Atualizar arquivos** (scripts, .env, etc.)

4. **Reabilitar tarefas:**
   ```powershell
   Enable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"
   Enable-ScheduledTask -TaskName "FFGYM\Watchdog"
   ```

5. **Testar:**
   ```powershell
   .\verificar_status.ps1 -Detailed
   ```

### Monitoramento Regular

**Semanal:**
- Verificar logs de erro: `.\verificar_status.ps1 -ShowLogs`
- Verificar espaço em disco: `Get-PSDrive C`
- Verificar últimos backups: `dir C:\Backups\FFGYM`

**Mensal:**
- Revisar taxa de sucesso dos envios no Supabase
- Verificar se WAHA precisa reconexão
- Limpar logs antigos manualmente se necessário

---

## Desinstalação

Para remover completamente a automação:

```powershell
# Remover tarefas agendadas
Unregister-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp" -Confirm:$false
Unregister-ScheduledTask -TaskName "FFGYM\Watchdog" -Confirm:$false
Unregister-ScheduledTask -TaskName "FFGYM\BackupDiario" -Confirm:$false

# Remover logs (opcional)
Remove-Item C:\Users\Lion\Desktop\FFGYM\logs\*.log -Force

# Remover backups (opcional)
Remove-Item C:\Backups\FFGYM\*.zip -Force
```

---

## Suporte

Para problemas ou dúvidas:

1. Verifique este README
2. Execute `verificar_status.ps1 -Detailed` para diagnosticar
3. Revise os logs em `C:\Users\Lion\Desktop\FFGYM\logs\`
4. Consulte a documentação principal em `COMECE_AQUI.md`

---

## Checklist de Instalação

- [ ] Python 3.8+ instalado e no PATH
- [ ] Arquivo `.env` configurado com credenciais válidas
- [ ] Dependências Python instaladas (`pip install -r requirements.txt`)
- [ ] Executado `instalar_automacao.bat` como Admin
- [ ] Tarefas agendadas criadas (verificado com `schtasks /Query /TN "FFGYM\*"`)
- [ ] Teste manual executado e bem-sucedido
- [ ] Logs gerados em `C:\Users\Lion\Desktop\FFGYM\logs\`
- [ ] Backups automáticos funcionando
- [ ] Watchdog monitorando a cada hora
- [ ] Status verificado com `verificar_status.ps1` - tudo OK

---

**Versão:** 1.0
**Última atualização:** 2025-10-05
**Compatibilidade:** Windows 10/11
