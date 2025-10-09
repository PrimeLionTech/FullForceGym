# Guia Rápido - Automação FFGYM Windows

## Instalação em 3 Passos

### 1. Configurar .env
```bash
# Copiar e editar
copy ops\.env.sample ops\.env
notepad ops\.env
```

### 2. Instalar (como Admin)
```cmd
cd C:\Users\Lion\Desktop\FFGYM\ops\windows
instalar_automacao.bat
```

### 3. Testar
```powershell
powershell -File testar_instalacao.ps1
```

---

## Comandos Essenciais

### Verificar Status
```powershell
cd C:\Users\Lion\Desktop\FFGYM\ops\windows
.\verificar_status.ps1
```

### Executar Envio Agora
```powershell
Start-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"
```

### Ver Último Log
```powershell
Get-ChildItem C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log | Sort-Object LastWriteTime -Descending | Select-Object -First 1 | Get-Content -Tail 30
```

### Listar Tarefas
```powershell
Get-ScheduledTask -TaskPath "\FFGYM\" | Format-Table TaskName, State, NextRunTime
```

### Desabilitar/Habilitar Envios
```powershell
# Desabilitar temporariamente
Disable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Reabilitar
Enable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"
```

---

## Estrutura de Arquivos

```
C:\Users\Lion\Desktop\FFGYM\
├── ops\windows\
│   ├── instalar_automacao.bat      # 🔧 Instalador mestre
│   ├── verificar_status.ps1        # 📊 Status do sistema
│   ├── testar_instalacao.ps1       # ✅ Teste completo
│   └── executar_com_log.bat        # 📝 Wrapper de envio
├── logs\
│   ├── envio_YYYYMMDD_HHMMSS.log  # 📄 Logs de envio
│   └── watchdog.log                # 📄 Log de monitoramento
└── ops\.env                         # ⚙️ Configurações

C:\Backups\FFGYM\
└── backup_YYYYMMDD_HHMMSS.zip      # 💾 Backups automáticos
```

---

## Tarefas Agendadas

| Tarefa | Horário | Função |
|--------|---------|--------|
| **EnvioDiarioWhatsApp** | 09:00 (Seg-Sex) | Envia mensagens WhatsApp |
| **Watchdog** | A cada hora | Monitora sistema |
| **BackupDiario** | 23:00 (diário) | Backup automático |

---

## Troubleshooting Rápido

### ❌ Tarefa não executa
```powershell
# Verificar estado
Get-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Forçar execução agora
Start-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"
```

### ❌ Python não encontrado
```cmd
# Reinstalar dependências
cd C:\Users\Lion\Desktop\FFGYM\scripts
pip install -r requirements.txt
```

### ❌ WAHA não responde
```powershell
# Testar manualmente
Invoke-WebRequest -Uri "https://your-app.up.railway.app/health"

# Se falhar: verificar Railway e rescanear QR code
```

### ❌ Erro de permissão
```powershell
# Executar PowerShell como Admin
# Win + X > "Windows PowerShell (Admin)"
```

---

## Monitoramento Diário

### Manhã (após execução)
```powershell
# Ver último log
Get-ChildItem C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log | Sort-Object LastWriteTime -Descending | Select-Object -First 1 | Get-Content -Tail 20

# Verificar se teve sucesso
Select-String -Path (Get-ChildItem C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName -Pattern "\[SUCESSO\]"
```

### Semanal
```powershell
# Status completo
.\verificar_status.ps1 -Detailed

# Verificar backups
Get-ChildItem C:\Backups\FFGYM\*.zip | Sort-Object LastWriteTime -Descending | Select-Object -First 5
```

---

## Comandos de Emergência

### Parar tudo imediatamente
```powershell
Disable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"
Disable-ScheduledTask -TaskName "FFGYM\Watchdog"
```

### Reiniciar sistema
```powershell
# Desabilitar tarefas
Disable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"

# Fazer backup manual
.\backup_diario.ps1

# Reabilitar
Enable-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp"
```

### Remover tudo
```powershell
# Remover tarefas
Unregister-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp" -Confirm:$false
Unregister-ScheduledTask -TaskName "FFGYM\Watchdog" -Confirm:$false
Unregister-ScheduledTask -TaskName "FFGYM\BackupDiario" -Confirm:$false

# Limpar logs (opcional)
Remove-Item C:\Users\Lion\Desktop\FFGYM\logs\*.log -Force
```

---

## Links Úteis

- **Documentação completa:** `C:\Users\Lion\Desktop\FFGYM\ops\windows\README_INSTALACAO.md`
- **Railway (WAHA):** https://railway.app
- **Supabase Dashboard:** https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj

---

## Checklist Diário

- [ ] Verificar logs do dia anterior
- [ ] Confirmar que envio foi executado (09:00)
- [ ] Verificar se há erros no watchdog
- [ ] Confirmar backup da noite anterior (23:00)

---

**Para ajuda completa, veja:** `README_INSTALACAO.md`
