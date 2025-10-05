# ============================================================
# Script de Teste - Validar Instalacao Completa
# ============================================================
# Funcao: Testa todos os componentes da automacao
# ============================================================

param(
    [switch]$Quick = $false  # Teste rapido (sem executar tarefas)
)

$BaseDir = "C:\Users\Lion\Desktop\FFGYM"
$TestResults = @()

function Test-Component {
    param(
        [string]$Name,
        [scriptblock]$Test,
        [string]$SuccessMessage,
        [string]$FailureMessage
    )

    Write-Host "`n[TESTE] $Name..." -ForegroundColor Cyan

    try {
        $Result = & $Test
        if ($Result) {
            Write-Host "[OK] $SuccessMessage" -ForegroundColor Green
            $script:TestResults += @{ Name = $Name; Status = "PASS"; Message = $SuccessMessage }
            return $true
        } else {
            Write-Host "[FALHA] $FailureMessage" -ForegroundColor Red
            $script:TestResults += @{ Name = $Name; Status = "FAIL"; Message = $FailureMessage }
            return $false
        }
    } catch {
        Write-Host "[ERRO] $($_.Exception.Message)" -ForegroundColor Red
        $script:TestResults += @{ Name = $Name; Status = "ERROR"; Message = $_.Exception.Message }
        return $false
    }
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " FFGYM - Teste de Instalacao da Automacao" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# Teste 1: Python instalado
Test-Component -Name "Python instalado" -Test {
    $version = & python --version 2>&1
    return $version -match "Python 3\.\d+"
} -SuccessMessage "Python detectado e funcional" -FailureMessage "Python nao encontrado ou versao invalida"

# Teste 2: Dependencias Python
Test-Component -Name "Dependencias Python" -Test {
    $modules = @("supabase", "requests", "python-dotenv", "openpyxl", "pandas")
    foreach ($module in $modules) {
        $check = & python -c "import $module" 2>&1
        if ($LASTEXITCODE -ne 0) {
            return $false
        }
    }
    return $true
} -SuccessMessage "Todos os modulos Python instalados" -FailureMessage "Faltam modulos Python - execute: pip install -r scripts/requirements.txt"

# Teste 3: Estrutura de diretorios
Test-Component -Name "Estrutura de diretorios" -Test {
    $dirs = @(
        "$BaseDir\scripts",
        "$BaseDir\ops\windows",
        "$BaseDir\logs",
        "C:\Backups\FFGYM"
    )
    foreach ($dir in $dirs) {
        if (-not (Test-Path $dir)) {
            return $false
        }
    }
    return $true
} -SuccessMessage "Todos os diretorios existem" -FailureMessage "Faltam diretorios - execute instalar_automacao.bat"

# Teste 4: Arquivo .env
Test-Component -Name "Arquivo .env" -Test {
    $envPath = "$BaseDir\ops\.env"
    if (-not (Test-Path $envPath)) {
        return $false
    }

    $content = Get-Content $envPath -Raw
    $required = @("SUPABASE_URL", "SUPABASE_SERVICE_ROLE", "WAHA_BASE_URL")

    foreach ($var in $required) {
        if ($content -notmatch "$var=.+") {
            return $false
        }
    }
    return $true
} -SuccessMessage "Arquivo .env configurado corretamente" -FailureMessage "Arquivo .env faltando ou incompleto"

# Teste 5: Scripts de automacao existem
Test-Component -Name "Scripts de automacao" -Test {
    $scripts = @(
        "$BaseDir\ops\windows\instalar_automacao.bat",
        "$BaseDir\ops\windows\executar_com_log.bat",
        "$BaseDir\ops\windows\agendar_envio_diario.ps1",
        "$BaseDir\ops\windows\verificar_status.ps1",
        "$BaseDir\ops\windows\watchdog.ps1",
        "$BaseDir\ops\windows\backup_diario.ps1"
    )

    foreach ($script in $scripts) {
        if (-not (Test-Path $script)) {
            return $false
        }
    }
    return $true
} -SuccessMessage "Todos os scripts de automacao presentes" -FailureMessage "Scripts de automacao faltando"

# Teste 6: Tarefas agendadas
Test-Component -Name "Tarefas agendadas" -Test {
    $tasks = @(
        "FFGYM\EnvioDiarioWhatsApp",
        "FFGYM\Watchdog",
        "FFGYM\BackupDiario"
    )

    foreach ($taskName in $tasks) {
        try {
            $task = Get-ScheduledTask -TaskName $taskName -ErrorAction Stop
            if ($task.State -eq "Disabled") {
                Write-Host "  [AVISO] Tarefa $taskName esta desabilitada" -ForegroundColor Yellow
            }
        } catch {
            return $false
        }
    }
    return $true
} -SuccessMessage "Todas as tarefas agendadas criadas" -FailureMessage "Tarefas agendadas faltando - execute instalar_automacao.bat como Admin"

# Teste 7: Conectividade WAHA
Test-Component -Name "Conectividade WAHA" -Test {
    $envPath = "$BaseDir\ops\.env"
    $WahaUrl = (Get-Content $envPath | Where-Object { $_ -match '^WAHA_BASE_URL=' }) -replace 'WAHA_BASE_URL=', '' -replace '"', '' -replace "'", ''

    if ([string]::IsNullOrEmpty($WahaUrl)) {
        return $false
    }

    try {
        $response = Invoke-WebRequest -Uri "$WahaUrl/health" -TimeoutSec 10 -UseBasicParsing -ErrorAction Stop
        return $response.StatusCode -eq 200
    } catch {
        return $false
    }
} -SuccessMessage "WAHA respondendo corretamente" -FailureMessage "WAHA nao acessivel - verifique Railway"

# Teste 8: Conectividade Supabase
Test-Component -Name "Conectividade Supabase" -Test {
    $testScript = @"
import os
import sys
from dotenv import load_dotenv
load_dotenv('$($BaseDir.Replace('\', '\\'))\\ops\\.env')
from supabase import create_client

try:
    url = os.getenv('SUPABASE_URL')
    key = os.getenv('SUPABASE_SERVICE_ROLE')
    client = create_client(url, key)
    result = client.table('leads').select('id').limit(1).execute()
    sys.exit(0)
except Exception as e:
    print(str(e))
    sys.exit(1)
"@

    $tempFile = [System.IO.Path]::GetTempFileName() + ".py"
    Set-Content -Path $tempFile -Value $testScript

    try {
        & python $tempFile 2>&1 | Out-Null
        $success = $LASTEXITCODE -eq 0
        Remove-Item $tempFile -Force
        return $success
    } catch {
        Remove-Item $tempFile -Force -ErrorAction SilentlyContinue
        return $false
    }
} -SuccessMessage "Supabase acessivel e autenticado" -FailureMessage "Supabase nao acessivel - verifique credenciais no .env"

# Testes adicionais (apenas se nao for Quick)
if (-not $Quick) {
    Write-Host "`n[INFO] Executando testes completos (pode demorar)..." -ForegroundColor Yellow

    # Teste 9: Executar watchdog
    Test-Component -Name "Executar watchdog" -Test {
        $watchdogPath = "$BaseDir\ops\windows\watchdog.ps1"
        & powershell -ExecutionPolicy Bypass -File $watchdogPath 2>&1 | Out-Null
        return $LASTEXITCODE -eq 0 -or $LASTEXITCODE -eq 1  # 0 = OK, 1 = avisos (ainda OK)
    } -SuccessMessage "Watchdog executado com sucesso" -FailureMessage "Watchdog falhou"

    # Teste 10: Simular execucao de envio (dry-run)
    Test-Component -Name "Teste de envio (simulado)" -Test {
        Write-Host "  [INFO] Esta e uma simulacao, nenhuma mensagem sera enviada" -ForegroundColor Gray

        # Verificar se script existe e tem sintaxe valida
        $scriptPath = "$BaseDir\scripts\enviar_diario.py"
        if (-not (Test-Path $scriptPath)) {
            return $false
        }

        # Validar sintaxe Python
        & python -m py_compile $scriptPath 2>&1 | Out-Null
        return $LASTEXITCODE -eq 0
    } -SuccessMessage "Script de envio sintaticamente correto" -FailureMessage "Script de envio tem erros de sintaxe"
}

# Relatorio final
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " Relatorio de Testes" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

$PassCount = ($TestResults | Where-Object { $_.Status -eq "PASS" }).Count
$FailCount = ($TestResults | Where-Object { $_.Status -eq "FAIL" }).Count
$ErrorCount = ($TestResults | Where-Object { $_.Status -eq "ERROR" }).Count
$TotalCount = $TestResults.Count

Write-Host "Total de testes: $TotalCount" -ForegroundColor White
Write-Host "  Passou: $PassCount" -ForegroundColor Green
Write-Host "  Falhou: $FailCount" -ForegroundColor Red
Write-Host "  Erro: $ErrorCount" -ForegroundColor Yellow
Write-Host ""

if ($FailCount -gt 0 -or $ErrorCount -gt 0) {
    Write-Host "Testes que falharam:" -ForegroundColor Red
    $TestResults | Where-Object { $_.Status -ne "PASS" } | ForEach-Object {
        Write-Host "  [X] $($_.Name): $($_.Message)" -ForegroundColor Red
    }
    Write-Host ""
    Write-Host "RESULTADO: INSTALACAO INCOMPLETA" -ForegroundColor Red
    Write-Host "Execute 'instalar_automacao.bat' como Administrador e tente novamente." -ForegroundColor Yellow
    exit 1
} else {
    Write-Host "RESULTADO: INSTALACAO COMPLETA E FUNCIONAL!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Proximos passos:" -ForegroundColor Cyan
    Write-Host "  1. Testar envio manual:" -ForegroundColor White
    Write-Host "     Start-ScheduledTask -TaskName 'FFGYM\EnvioDiarioWhatsApp'" -ForegroundColor Gray
    Write-Host "  2. Verificar logs:" -ForegroundColor White
    Write-Host "     Get-ChildItem C:\Users\Lion\Desktop\FFGYM\logs\envio_*.log | Select-Object -First 1 | Get-Content" -ForegroundColor Gray
    Write-Host "  3. Monitorar status:" -ForegroundColor White
    Write-Host "     .\verificar_status.ps1 -Detailed" -ForegroundColor Gray
    Write-Host ""
    exit 0
}
