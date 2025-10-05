@echo off
REM ================================================
REM Script de Monitoramento - Sistema FFGYM
REM ================================================
REM Executa verificacao de saude de todos componentes
REM Gera: status_sistema.json e monitoramento.log
REM ================================================

echo.
echo ================================================
echo   FFGYM - Monitoramento do Sistema
echo ================================================
echo.

cd /d "%~dp0"

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    echo Por favor, instale Python 3.8+ de python.org
    pause
    exit /b 1
)

REM Verificar se dependências estão instaladas
python -c "import supabase" >nul 2>&1
if errorlevel 1 (
    echo [AVISO] Dependencias nao instaladas. Instalando...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERRO] Falha ao instalar dependencias
        pause
        exit /b 1
    )
)

echo [INFO] Executando monitoramento...
echo.

python monitorar_sistema.py

set EXIT_CODE=%errorlevel%

echo.
echo ================================================

if %EXIT_CODE%==0 (
    echo [OK] Monitoramento concluido: Sistema Saudavel
    echo      Status: status_sistema.json
    echo      Log: monitoramento.log
) else if %EXIT_CODE%==1 (
    echo [CRITICO] Sistema com problemas criticos!
    echo           Verifique o log para detalhes.
) else if %EXIT_CODE%==2 (
    echo [AVISO] Sistema operacional com avisos
    echo        Revise status_sistema.json
)

echo ================================================
echo.

REM Pausar apenas se executado com duplo clique (nao via Task Scheduler)
echo %cmdcmdline% | find /i "%~0" >nul
if not errorlevel 1 pause

exit /b %EXIT_CODE%
