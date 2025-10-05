# ============================================================
# PowerShell Script - Configurar Task Scheduler para Envio Diario
# ============================================================
# Executa: Como Administrador
# Funcao: Cria tarefa agendada programaticamente (alternativa ao XML)
# ============================================================

param(
    [string]$BaseDir = "C:\Users\Lion\Desktop\FFGYM",
    [string]$ExecutionTime = "09:00",
    [switch]$RemoveFirst = $false
)

# Verificar permissoes de administrador
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "[ERRO] Este script precisa ser executado como Administrador!" -ForegroundColor Red
    Write-Host "Clique com botao direito no PowerShell e selecione 'Executar como administrador'" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " Configurando Task Scheduler - Envio Diario WhatsApp" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Definir variaveis
$TaskName = "FFGYM\EnvioDiarioWhatsApp"
$TaskPath = "\FFGYM\"
$ScriptPath = Join-Path $BaseDir "ops\windows\executar_com_log.bat"
$LogsDir = Join-Path $BaseDir "logs"

# Verificar se script existe
if (-not (Test-Path $ScriptPath)) {
    Write-Host "[ERRO] Script nao encontrado: $ScriptPath" -ForegroundColor Red
    exit 1
}

# Remover tarefa existente se solicitado
if ($RemoveFirst) {
    Write-Host "[INFO] Removendo tarefa existente..." -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
}

# Criar acao (executar o wrapper batch)
$Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$ScriptPath`"" -WorkingDirectory $BaseDir

# Criar trigger (diariamente as 09:00, apenas dias uteis)
$Trigger = New-ScheduledTaskTrigger -Daily -At $ExecutionTime -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday

# Configuracoes adicionais
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 5) `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)

# Criar principal (usuario SYSTEM para rodar em background)
$Principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

# Registrar tarefa
try {
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $Action `
        -Trigger $Trigger `
        -Settings $Settings `
        -Principal $Principal `
        -Description "Envio diario automatizado de mensagens WhatsApp para reativacao de alunos inativos (FFGYM)" `
        -Force | Out-Null

    Write-Host "[OK] Tarefa agendada criada com sucesso!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Detalhes da tarefa:" -ForegroundColor Cyan
    Write-Host "  Nome: $TaskName" -ForegroundColor White
    Write-Host "  Horario: $ExecutionTime (dias uteis)" -ForegroundColor White
    Write-Host "  Script: $ScriptPath" -ForegroundColor White
    Write-Host "  Logs: $LogsDir" -ForegroundColor White
    Write-Host "  Retry: 3 tentativas com intervalo de 5min" -ForegroundColor White
    Write-Host ""

    # Verificar proxima execucao
    $Task = Get-ScheduledTask -TaskName $TaskName
    $TaskInfo = Get-ScheduledTaskInfo -TaskName $TaskName

    Write-Host "Proxima execucao: $($TaskInfo.NextRunTime)" -ForegroundColor Yellow
    Write-Host ""

    # Perguntar se deseja testar agora
    $TestNow = Read-Host "Deseja executar a tarefa agora para testar? (S/N)"
    if ($TestNow -eq 'S' -or $TestNow -eq 's') {
        Write-Host ""
        Write-Host "[INFO] Iniciando execucao de teste..." -ForegroundColor Yellow
        Start-ScheduledTask -TaskName $TaskName
        Start-Sleep -Seconds 2

        $TaskInfo = Get-ScheduledTaskInfo -TaskName $TaskName
        Write-Host "Status: $($TaskInfo.LastTaskResult)" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Verifique os logs em: $LogsDir" -ForegroundColor Yellow
    }

} catch {
    Write-Host "[ERRO] Falha ao criar tarefa agendada:" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " Comandos uteis:" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Ver detalhes: Get-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
Write-Host "  Executar agora: Start-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
Write-Host "  Desabilitar: Disable-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
Write-Host "  Remover: Unregister-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
Write-Host ""
