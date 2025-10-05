@echo off
REM ============================================================
REM Wrapper para Executar Scripts com Log Automatico
REM ============================================================
REM Uso: executar_com_log.bat
REM Funcao: Executa enviar_diario.py capturando stdout/stderr
REM ============================================================

setlocal enabledelayedexpansion

REM Definir variaveis
set "BASE_DIR=C:\Users\Lion\Desktop\FFGYM"
set "SCRIPTS_DIR=%BASE_DIR%\scripts"
set "LOGS_DIR=%BASE_DIR%\logs"
set "ENV_FILE=%BASE_DIR%\ops\.env"

REM Gerar timestamp para log
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set "TIMESTAMP=%datetime:~0,4%-%datetime:~4,2%-%datetime:~6,2%_%datetime:~8,2%-%datetime:~10,2%-%datetime:~12,2%"
set "LOG_FILE=%LOGS_DIR%\envio_%TIMESTAMP%.log"

REM Criar cabecalho do log
echo ============================================================ > "%LOG_FILE%"
echo  FFGYM - Envio Diario WhatsApp >> "%LOG_FILE%"
echo  Data/Hora: %TIMESTAMP% >> "%LOG_FILE%"
echo ============================================================ >> "%LOG_FILE%"
echo. >> "%LOG_FILE%"

REM Mudar para diretorio de scripts
cd /d "%SCRIPTS_DIR%"

REM Verificar se .env existe
if not exist "%ENV_FILE%" (
    echo [ERRO] Arquivo .env nao encontrado: %ENV_FILE% >> "%LOG_FILE%"
    echo [ERRO] Execucao abortada >> "%LOG_FILE%"
    exit /b 1
)

REM Executar script Python e capturar output
echo [INFO] Iniciando envio_diario.py... >> "%LOG_FILE%"
echo. >> "%LOG_FILE%"

python enviar_diario.py >> "%LOG_FILE%" 2>&1

REM Capturar codigo de saida
set EXIT_CODE=%errorLevel%

echo. >> "%LOG_FILE%"
echo ============================================================ >> "%LOG_FILE%"
if %EXIT_CODE% equ 0 (
    echo [SUCESSO] Script executado sem erros >> "%LOG_FILE%"
) else (
    echo [ERRO] Script terminou com codigo de erro: %EXIT_CODE% >> "%LOG_FILE%"
)
echo ============================================================ >> "%LOG_FILE%"

REM Manter apenas ultimos 30 dias de logs
forfiles /P "%LOGS_DIR%" /M "envio_*.log" /D -30 /C "cmd /c del @path" 2>nul

exit /b %EXIT_CODE%
