# ============================================================
# PowerShell Script - Verificar Status da Automacao
# ============================================================
# Funcao: Verifica tarefas agendadas, ultimos logs, conectividade
# ============================================================

param(
    [switch]$Detailed = $false,
    [switch]$ShowLogs = $false
)

$BaseDir = "C:\Users\Lion\Desktop\FFGYM"
$LogsDir = Join-Path $BaseDir "logs"
$EnvFile = Join-Path $BaseDir "ops\.env"

# Funcao auxiliar para exibir status colorido
function Show-Status {
    param(
        [string]$Message,
        [string]$Status  # OK, ERRO, AVISO, INFO
    )

    $Color = switch ($Status) {
        "OK"    { "Green" }
        "ERRO"  { "Red" }
        "AVISO" { "Yellow" }
        default { "Cyan" }
    }

    Write-Host "[$Status] " -ForegroundColor $Color -NoNewline
    Write-Host $Message
}

# Banner
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " FFGYM - Status da Automacao WhatsApp" -ForegroundColor Cyan
Write-Host " Data/Hora: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Verificar tarefas agendadas
Write-Host "[1/6] Verificando tarefas agendadas..." -ForegroundColor White
Write-Host ""

$Tasks = @(
    "FFGYM\EnvioDiarioWhatsApp",
    "FFGYM\Watchdog",
    "FFGYM\BackupDiario"
)

foreach ($TaskName in $Tasks) {
    try {
        $Task = Get-ScheduledTask -TaskName $TaskName -ErrorAction Stop
        $TaskInfo = Get-ScheduledTaskInfo -TaskName $TaskName

        $StatusText = switch ($Task.State) {
            "Ready"    { "OK" }
            "Running"  { "INFO" }
            "Disabled" { "AVISO" }
            default    { "ERRO" }
        }

        Show-Status "$TaskName - $($Task.State)" $StatusText

        if ($Detailed) {
            Write-Host "    Proxima execucao: $($TaskInfo.NextRunTime)" -ForegroundColor Gray
            Write-Host "    Ultima execucao: $($TaskInfo.LastRunTime)" -ForegroundColor Gray
            Write-Host "    Resultado: $($TaskInfo.LastTaskResult)" -ForegroundColor Gray
            Write-Host ""
        }

    } catch {
        Show-Status "$TaskName - Nao encontrada" "AVISO"
    }
}

Write-Host ""

# 2. Verificar Python e dependencias
Write-Host "[2/6] Verificando Python..." -ForegroundColor White
Write-Host ""

try {
    $PythonVersion = & python --version 2>&1
    Show-Status "Python instalado: $PythonVersion" "OK"
} catch {
    Show-Status "Python nao encontrado" "ERRO"
}

Write-Host ""

# 3. Verificar arquivo .env
Write-Host "[3/6] Verificando configuracao..." -ForegroundColor White
Write-Host ""

if (Test-Path $EnvFile) {
    Show-Status "Arquivo .env encontrado" "OK"

    if ($Detailed) {
        $EnvContent = Get-Content $EnvFile | Where-Object { $_ -match '^\w+=' -and $_ -notmatch '^#' }
        Write-Host "    Variaveis configuradas: $($EnvContent.Count)" -ForegroundColor Gray
    }
} else {
    Show-Status "Arquivo .env NAO encontrado em $EnvFile" "ERRO"
}

Write-Host ""

# 4. Verificar conectividade WAHA
Write-Host "[4/6] Verificando conectividade WAHA..." -ForegroundColor White
Write-Host ""

if (Test-Path $EnvFile) {
    # Ler variavel WAHA_BASE_URL do .env
    $WahaUrl = (Get-Content $EnvFile | Where-Object { $_ -match '^WAHA_BASE_URL=' }) -replace 'WAHA_BASE_URL=', '' -replace '"', ''

    if ($WahaUrl) {
        try {
            $Response = Invoke-WebRequest -Uri "$WahaUrl/health" -TimeoutSec 10 -UseBasicParsing -ErrorAction Stop
            if ($Response.StatusCode -eq 200) {
                Show-Status "WAHA respondendo em $WahaUrl" "OK"
            } else {
                Show-Status "WAHA retornou status $($Response.StatusCode)" "AVISO"
            }
        } catch {
            Show-Status "WAHA nao acessivel em $WahaUrl" "ERRO"
            if ($Detailed) {
                Write-Host "    Erro: $($_.Exception.Message)" -ForegroundColor Gray
            }
        }
    } else {
        Show-Status "WAHA_BASE_URL nao configurada no .env" "AVISO"
    }
} else {
    Show-Status "Nao foi possivel verificar (sem .env)" "AVISO"
}

Write-Host ""

# 5. Verificar logs recentes
Write-Host "[5/6] Verificando logs recentes..." -ForegroundColor White
Write-Host ""

if (Test-Path $LogsDir) {
    $RecentLogs = Get-ChildItem -Path $LogsDir -Filter "envio_*.log" -File |
                  Sort-Object LastWriteTime -Descending |
                  Select-Object -First 5

    if ($RecentLogs.Count -gt 0) {
        Show-Status "Encontrados $($RecentLogs.Count) logs recentes" "OK"

        foreach ($Log in $RecentLogs) {
            Write-Host "    $($Log.Name) - $($Log.LastWriteTime.ToString('yyyy-MM-dd HH:mm'))" -ForegroundColor Gray

            if ($ShowLogs) {
                $LogContent = Get-Content $Log.FullName -Tail 5
                foreach ($Line in $LogContent) {
                    Write-Host "      $Line" -ForegroundColor DarkGray
                }
                Write-Host ""
            }
        }

        # Verificar se tem erros no ultimo log
        $LastLog = $RecentLogs[0]
        $HasErrors = Select-String -Path $LastLog.FullName -Pattern "\[ERRO\]" -Quiet

        if ($HasErrors) {
            Show-Status "Ultimo log contem erros! Revisar $($LastLog.Name)" "AVISO"
        } else {
            Show-Status "Ultimo log sem erros aparentes" "OK"
        }

    } else {
        Show-Status "Nenhum log encontrado em $LogsDir" "AVISO"
    }
} else {
    Show-Status "Diretorio de logs nao existe: $LogsDir" "AVISO"
}

Write-Host ""

# 6. Verificar backups
Write-Host "[6/6] Verificando backups..." -ForegroundColor White
Write-Host ""

$BackupsDir = "C:\Backups\FFGYM"

if (Test-Path $BackupsDir) {
    $RecentBackups = Get-ChildItem -Path $BackupsDir -Filter "backup_*.zip" -File |
                     Sort-Object LastWriteTime -Descending |
                     Select-Object -First 3

    if ($RecentBackups.Count -gt 0) {
        Show-Status "Encontrados $($RecentBackups.Count) backups recentes" "OK"

        foreach ($Backup in $RecentBackups) {
            $SizeMB = [math]::Round($Backup.Length / 1MB, 2)
            Write-Host "    $($Backup.Name) - $($Backup.LastWriteTime.ToString('yyyy-MM-dd HH:mm')) - $SizeMB MB" -ForegroundColor Gray
        }
    } else {
        Show-Status "Nenhum backup encontrado" "AVISO"
    }
} else {
    Show-Status "Diretorio de backups nao existe: $BackupsDir" "AVISO"
}

Write-Host ""

# Resumo final
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " Resumo:" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Contar status
$OkCount = 0
$ErrorCount = 0
$WarningCount = 0

# Logica simplificada de contagem (baseado nas verificacoes acima)
Write-Host "Para detalhes completos execute com -Detailed" -ForegroundColor Yellow
Write-Host "Para ver conteudo dos logs execute com -ShowLogs" -ForegroundColor Yellow
Write-Host ""
Write-Host "Comandos uteis:" -ForegroundColor Cyan
Write-Host "  Executar envio agora: Start-ScheduledTask -TaskName 'FFGYM\EnvioDiarioWhatsApp'" -ForegroundColor White
Write-Host "  Ver tarefa: Get-ScheduledTask -TaskName 'FFGYM\EnvioDiarioWhatsApp'" -ForegroundColor White
Write-Host "  Ver ultimo log: Get-Content '$LogsDir\envio_*.log' | Select-Object -Last 20" -ForegroundColor White
Write-Host ""
