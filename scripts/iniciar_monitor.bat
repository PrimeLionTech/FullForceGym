@echo off
REM ========================================
REM FFGYM - Iniciar Monitor WAHA
REM ========================================

echo.
echo ==========================================
echo   FFGYM - Monitor WAHA WhatsApp
echo ==========================================
echo.

cd /d "%~dp0"

echo [INFO] Diretorio: %CD%
echo [INFO] Verificando Python...

python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERRO] Python nao encontrado!
    echo [INFO] Instale Python em: https://python.org
    pause
    exit /b 1
)

echo [OK] Python instalado
echo.

echo [INFO] Verificando arquivo .env...
if not exist ".env" (
    echo [ERRO] Arquivo .env nao encontrado!
    echo [INFO] Copie .env.sample para .env e configure
    pause
    exit /b 1
)

echo [OK] Arquivo .env encontrado
echo.

echo [INFO] Iniciando Monitor WAHA...
echo [INFO] Pressione CTRL+C para parar
echo.
echo ==========================================
echo.

python waha_monitor_simple.py

echo.
echo ==========================================
echo [INFO] Monitor encerrado
echo ==========================================
pause
