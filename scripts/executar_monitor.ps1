#!/usr/bin/env pwsh
# ================================================
# Script de Monitoramento - Sistema FFGYM
# ================================================
# Executa verificacao de saude de todos componentes
# Gera: status_sistema.json e monitoramento.log
# ================================================

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  FFGYM - Monitoramento do Sistema" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Mudar para diretório do script
Set-Location $PSScriptRoot

# Verificar Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "[INFO] Python encontrado: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERRO] Python não encontrado!" -ForegroundColor Red
    Write-Host "       Instale Python 3.8+ de python.org" -ForegroundColor Yellow
    Read-Host "Pressione Enter para sair"
    exit 1
}

# Verificar dependências
try {
    python -c "import supabase" 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "Módulo supabase não encontrado"
    }
} catch {
    Write-Host "[AVISO] Dependências não instaladas. Instalando..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERRO] Falha ao instalar dependências" -ForegroundColor Red
        Read-Host "Pressione Enter para sair"
        exit 1
    }
}

Write-Host "[INFO] Executando monitoramento..." -ForegroundColor Cyan
Write-Host ""

# Executar script de monitoramento
python monitorar_sistema.py

$exitCode = $LASTEXITCODE

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan

if ($exitCode -eq 0) {
    Write-Host "[OK] Monitoramento concluído: Sistema Saudável" -ForegroundColor Green
    Write-Host "     Status: status_sistema.json" -ForegroundColor Gray
    Write-Host "     Log: monitoramento.log" -ForegroundColor Gray
} elseif ($exitCode -eq 1) {
    Write-Host "[CRÍTICO] Sistema com problemas críticos!" -ForegroundColor Red
    Write-Host "          Verifique o log para detalhes." -ForegroundColor Yellow
} elseif ($exitCode -eq 2) {
    Write-Host "[AVISO] Sistema operacional com avisos" -ForegroundColor Yellow
    Write-Host "        Revise status_sistema.json" -ForegroundColor Gray
}

Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Pausar se executado interativamente
if ($Host.Name -eq "ConsoleHost") {
    Read-Host "Pressione Enter para sair"
}

exit $exitCode
