# ============================================================
# PowerShell Script - Watchdog (Monitoramento Automatico)
# ============================================================
# Executa: A cada hora via Task Scheduler
# Funcao: Monitora saude do sistema e envia alertas
# ============================================================

param(
    [string]$BaseDir = "C:\Users\Lion\Desktop\FFGYM",
    [string]$EmailTo = "",  # Deixe vazio para desabilitar email
    [string]$SmtpServer = "",
    [string]$SmtpFrom = ""
)

$LogsDir = Join-Path $BaseDir "logs"
$WatchdogLog = Join-Path $LogsDir "watchdog.log"
$EnvFile = Join-Path $BaseDir "ops\.env"

# Funcao para adicionar entrada no log
function Write-Log {
    param(
        [string]$Message,
        [string]$Level = "INFO"  # INFO, WARN, ERROR
    )

    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $LogEntry = "[$Timestamp] [$Level] $Message"

    # Escrever no arquivo
    Add-Content -Path $WatchdogLog -Value $LogEntry

    # Exibir no console (para debug)
    $Color = switch ($Level) {
        "ERROR" { "Red" }
        "WARN"  { "Yellow" }
        default { "White" }
    }
    Write-Host $LogEntry -ForegroundColor $Color
}

# Funcao para enviar email de alerta
function Send-Alert {
    param(
        [string]$Subject,
        [string]$Body
    )

    if ([string]::IsNullOrEmpty($EmailTo) -or [string]::IsNullOrEmpty($SmtpServer)) {
        Write-Log "Email nao configurado, alerta nao enviado: $Subject" "WARN"
        return
    }

    try {
        Send-MailMessage `
            -To $EmailTo `
            -From $SmtpFrom `
            -Subject "[FFGYM Watchdog] $Subject" `
            -Body $Body `
            -SmtpServer $SmtpServer `
            -ErrorAction Stop

        Write-Log "Email de alerta enviado: $Subject" "INFO"
    } catch {
        Write-Log "Falha ao enviar email: $($_.Exception.Message)" "ERROR"
    }
}

# Iniciar watchdog
Write-Log "=== Iniciando verificacao do Watchdog ===" "INFO"

$Issues = @()

# 1. Verificar conectividade WAHA
Write-Log "Verificando WAHA..." "INFO"

if (Test-Path $EnvFile) {
    $WahaUrl = (Get-Content $EnvFile | Where-Object { $_ -match '^WAHA_BASE_URL=' }) -replace 'WAHA_BASE_URL=', '' -replace '"', '' -replace "'", ''

    if (-not [string]::IsNullOrEmpty($WahaUrl)) {
        try {
            $Response = Invoke-WebRequest -Uri "$WahaUrl/health" -TimeoutSec 10 -UseBasicParsing -ErrorAction Stop

            if ($Response.StatusCode -eq 200) {
                Write-Log "WAHA respondendo corretamente ($WahaUrl)" "INFO"
            } else {
                $Issues += "WAHA retornou status HTTP $($Response.StatusCode)"
                Write-Log "WAHA retornou status inesperado: $($Response.StatusCode)" "ERROR"
            }
        } catch {
            $Issues += "WAHA nao acessivel em $WahaUrl"
            Write-Log "WAHA nao acessivel: $($_.Exception.Message)" "ERROR"
        }
    } else {
        Write-Log "WAHA_BASE_URL nao configurada no .env" "WARN"
    }
} else {
    $Issues += "Arquivo .env nao encontrado"
    Write-Log "Arquivo .env nao encontrado: $EnvFile" "ERROR"
}

# 2. Verificar conectividade Supabase
Write-Log "Verificando Supabase..." "INFO"

if (Test-Path $EnvFile) {
    $SupabaseUrl = (Get-Content $EnvFile | Where-Object { $_ -match '^SUPABASE_URL=' }) -replace 'SUPABASE_URL=', '' -replace '"', '' -replace "'", ''

    if (-not [string]::IsNullOrEmpty($SupabaseUrl)) {
        try {
            # Testar conectividade basica (apenas URL, sem autenticacao)
            $Response = Invoke-WebRequest -Uri "$SupabaseUrl/rest/v1/" -TimeoutSec 10 -UseBasicParsing -ErrorAction Stop

            # Supabase retorna 401 sem auth, mas isso significa que esta acessivel
            if ($Response.StatusCode -eq 200 -or $Response.StatusCode -eq 401) {
                Write-Log "Supabase acessivel ($SupabaseUrl)" "INFO"
            } else {
                Write-Log "Supabase retornou status: $($Response.StatusCode)" "WARN"
            }
        } catch {
            # 401 Unauthorized e esperado sem credenciais
            if ($_.Exception.Response.StatusCode.value__ -eq 401) {
                Write-Log "Supabase acessivel (401 esperado sem auth)" "INFO"
            } else {
                $Issues += "Supabase nao acessivel em $SupabaseUrl"
                Write-Log "Supabase nao acessivel: $($_.Exception.Message)" "ERROR"
            }
        }
    } else {
        Write-Log "SUPABASE_URL nao configurada no .env" "WARN"
    }
}

# 3. Verificar se tarefa agendada esta habilitada
Write-Log "Verificando tarefa agendada..." "INFO"

try {
    $Task = Get-ScheduledTask -TaskName "FFGYM\EnvioDiarioWhatsApp" -ErrorAction Stop

    if ($Task.State -eq "Disabled") {
        $Issues += "Tarefa agendada esta desabilitada"
        Write-Log "Tarefa agendada DESABILITADA!" "ERROR"
    } elseif ($Task.State -eq "Ready") {
        Write-Log "Tarefa agendada ativa e pronta" "INFO"
    } else {
        Write-Log "Tarefa agendada em estado: $($Task.State)" "INFO"
    }

    # Verificar ultimas execucoes
    $TaskInfo = Get-ScheduledTaskInfo -TaskName "FFGYM\EnvioDiarioWhatsApp"

    if ($TaskInfo.LastTaskResult -ne 0) {
        Write-Log "Ultima execucao da tarefa retornou erro: $($TaskInfo.LastTaskResult)" "WARN"
    }

} catch {
    $Issues += "Tarefa agendada nao encontrada"
    Write-Log "Tarefa agendada nao encontrada" "ERROR"
}

# 4. Verificar logs recentes por erros
Write-Log "Analisando logs recentes..." "INFO"

if (Test-Path $LogsDir) {
    $RecentLogs = Get-ChildItem -Path $LogsDir -Filter "envio_*.log" -File |
                  Sort-Object LastWriteTime -Descending |
                  Select-Object -First 3

    $ErrorCount = 0
    foreach ($Log in $RecentLogs) {
        $ErrorLines = Select-String -Path $Log.FullName -Pattern "\[ERRO\]" -AllMatches

        if ($ErrorLines) {
            $ErrorCount += $ErrorLines.Count
        }
    }

    if ($ErrorCount -gt 5) {
        $Issues += "Detectados $ErrorCount erros nos ultimos 3 logs"
        Write-Log "Alto numero de erros detectados nos logs recentes: $ErrorCount" "WARN"
    } else {
        Write-Log "Logs recentes sem erros criticos (total: $ErrorCount)" "INFO"
    }
} else {
    Write-Log "Diretorio de logs nao existe" "WARN"
}

# 5. Verificar espaco em disco
Write-Log "Verificando espaco em disco..." "INFO"

$Drive = Get-PSDrive -Name C
$FreeSpaceGB = [math]::Round($Drive.Free / 1GB, 2)
$UsedPercentage = [math]::Round((($Drive.Used / ($Drive.Used + $Drive.Free)) * 100), 2)

Write-Log "Espaco livre no disco C: $FreeSpaceGB GB ($UsedPercentage% usado)" "INFO"

if ($FreeSpaceGB -lt 5) {
    $Issues += "Espaco em disco baixo: $FreeSpaceGB GB restantes"
    Write-Log "AVISO: Espaco em disco baixo!" "WARN"
}

# 6. Limpar logs antigos (manter ultimos 30 dias)
Write-Log "Limpando logs antigos..." "INFO"

if (Test-Path $LogsDir) {
    $OldLogs = Get-ChildItem -Path $LogsDir -Filter "envio_*.log" -File |
               Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-30) }

    if ($OldLogs.Count -gt 0) {
        foreach ($OldLog in $OldLogs) {
            Remove-Item $OldLog.FullName -Force
            Write-Log "Log antigo removido: $($OldLog.Name)" "INFO"
        }
    } else {
        Write-Log "Nenhum log antigo para limpar" "INFO"
    }
}

# Limpar proprio log do watchdog (manter ultimos 90 dias)
if (Test-Path $WatchdogLog) {
    $LogSize = (Get-Item $WatchdogLog).Length / 1MB

    if ($LogSize -gt 10) {
        # Manter apenas ultimas 1000 linhas
        $Content = Get-Content $WatchdogLog -Tail 1000
        Set-Content -Path $WatchdogLog -Value $Content
        Write-Log "Log do watchdog truncado (era ${LogSize}MB)" "INFO"
    }
}

# Finalizar e enviar alertas se necessario
Write-Log "=== Verificacao do Watchdog concluida ===" "INFO"

if ($Issues.Count -gt 0) {
    Write-Log "TOTAL DE PROBLEMAS DETECTADOS: $($Issues.Count)" "ERROR"

    $AlertBody = @"
O Watchdog do FFGYM detectou os seguintes problemas:

$($Issues | ForEach-Object { "- $_" } | Out-String)

Data/Hora: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

Verifique os logs em: $LogsDir

---
Este e um alerta automatico do sistema FFGYM.
"@

    Send-Alert -Subject "ALERTA: $($Issues.Count) problema(s) detectado(s)" -Body $AlertBody

    # Retornar codigo de erro
    exit 1
} else {
    Write-Log "Sistema operando normalmente" "INFO"
    exit 0
}
