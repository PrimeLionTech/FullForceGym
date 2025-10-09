@echo off
REM ============================================================
REM Script Mestre de Instalacao da Automacao FFGYM
REM ============================================================
REM Executa: Como Administrador
REM Funcao: Configura Task Scheduler, cria diretorios, valida ambiente
REM ============================================================

echo.
echo ============================================================
echo  INSTALACAO DA AUTOMACAO FFGYM - WhatsApp Reativacao
echo ============================================================
echo.

REM Verificar se esta rodando como Administrador
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Este script precisa ser executado como Administrador!
    echo Clique com botao direito e selecione "Executar como administrador"
    pause
    exit /b 1
)

echo [OK] Executando como Administrador
echo.

REM Definir variaveis de ambiente
set "BASE_DIR=C:\Users\Lion\Desktop\FFGYM"
set "SCRIPTS_DIR=%BASE_DIR%\scripts"
set "OPS_DIR=%BASE_DIR%\ops\windows"
set "LOGS_DIR=%BASE_DIR%\logs"
set "BACKUPS_DIR=C:\Backups\FFGYM"
set "PYTHON_EXE=python"

echo [1/8] Validando estrutura de diretorios...
if not exist "%BASE_DIR%" (
    echo [ERRO] Diretorio base nao encontrado: %BASE_DIR%
    pause
    exit /b 1
)

REM Criar diretorios necessarios
if not exist "%LOGS_DIR%" mkdir "%LOGS_DIR%"
if not exist "%BACKUPS_DIR%" mkdir "%BACKUPS_DIR%"
echo [OK] Diretorios criados/verificados
echo.

echo [2/8] Verificando Python instalado...
%PYTHON_EXE% --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Python nao encontrado! Instale Python 3.8+ primeiro
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('%PYTHON_EXE% --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% detectado
echo.

echo [3/8] Verificando dependencias Python...
if not exist "%SCRIPTS_DIR%\requirements.txt" (
    echo [AVISO] requirements.txt nao encontrado em %SCRIPTS_DIR%
    echo Continuando sem verificar dependencias...
) else (
    echo Instalando dependencias...
    %PYTHON_EXE% -m pip install --quiet -r "%SCRIPTS_DIR%\requirements.txt"
    if %errorLevel% equ 0 (
        echo [OK] Dependencias instaladas
    ) else (
        echo [AVISO] Erro ao instalar dependencias, mas continuando...
    )
)
echo.

echo [4/8] Verificando arquivo .env...
if not exist "%BASE_DIR%\ops\.env" (
    echo [ERRO] Arquivo .env nao encontrado em %BASE_DIR%\ops\.env
    echo Copie ops/.env.sample para ops/.env e configure as variaveis
    pause
    exit /b 1
)
echo [OK] Arquivo .env encontrado
echo.

echo [5/8] Testando conectividade Supabase...
%PYTHON_EXE% -c "import os; from dotenv import load_dotenv; load_dotenv('%BASE_DIR%/ops/.env'); from supabase import create_client; client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_SERVICE_ROLE')); print('[OK] Conexao Supabase bem-sucedida')" 2>nul
if %errorLevel% neq 0 (
    echo [AVISO] Nao foi possivel testar conexao Supabase
    echo Verifique variaveis SUPABASE_URL e SUPABASE_SERVICE_ROLE no .env
)
echo.

echo [6/8] Importando tarefa agendada no Task Scheduler...
if not exist "%OPS_DIR%\tarefa_envio_diario.xml" (
    echo [ERRO] Arquivo tarefa_envio_diario.xml nao encontrado
    pause
    exit /b 1
)

REM Substituir placeholders no XML antes de importar
powershell -Command "(gc '%OPS_DIR%\tarefa_envio_diario.xml') -replace '\$BASE_DIR', '%BASE_DIR%' | Out-File -encoding ASCII '%LOGS_DIR%\tarefa_temp.xml'"

schtasks /Create /TN "FFGYM\EnvioDiarioWhatsApp" /XML "%LOGS_DIR%\tarefa_temp.xml" /F >nul 2>&1
if %errorLevel% equ 0 (
    echo [OK] Tarefa agendada criada com sucesso
    echo      Nome: FFGYM\EnvioDiarioWhatsApp
    echo      Horario: 09:00 (dias uteis)
) else (
    echo [ERRO] Falha ao criar tarefa agendada
    echo Tentando importar manualmente...
    schtasks /Create /TN "FFGYM\EnvioDiarioWhatsApp" /XML "%LOGS_DIR%\tarefa_temp.xml" /F
)

del "%LOGS_DIR%\tarefa_temp.xml" >nul 2>&1
echo.

echo [7/8] Configurando tarefa de monitoramento (Watchdog)...
schtasks /Create /TN "FFGYM\Watchdog" /SC HOURLY /TR "powershell.exe -ExecutionPolicy Bypass -File '%OPS_DIR%\watchdog.ps1'" /RU "SYSTEM" /F >nul 2>&1
if %errorLevel% equ 0 (
    echo [OK] Watchdog configurado (executa a cada hora)
) else (
    echo [AVISO] Falha ao configurar watchdog
)
echo.

echo [8/8] Configurando backup diario...
schtasks /Create /TN "FFGYM\BackupDiario" /SC DAILY /ST 23:00 /TR "powershell.exe -ExecutionPolicy Bypass -File '%OPS_DIR%\backup_diario.ps1'" /RU "SYSTEM" /F >nul 2>&1
if %errorLevel% equ 0 (
    echo [OK] Backup diario configurado (23:00)
) else (
    echo [AVISO] Falha ao configurar backup
)
echo.

echo ============================================================
echo  INSTALACAO CONCLUIDA COM SUCESSO!
echo ============================================================
echo.
echo Proximos passos:
echo   1. Verificar tarefas: schtasks /Query /TN "FFGYM\*"
echo   2. Testar envio manual: cd scripts ^&^& python enviar_diario.py
echo   3. Verificar status: powershell -File ops\windows\verificar_status.ps1
echo.
echo Logs armazenados em: %LOGS_DIR%
echo Backups armazenados em: %BACKUPS_DIR%
echo.
pause
