@echo off
REM ================================================
REM Criar Tarefa Agendada - Monitoramento FFGYM
REM ================================================
REM Cria tarefa no Windows Task Scheduler para
REM executar monitoramento a cada 5 minutos
REM ================================================
REM REQUER: Executar como Administrador
REM ================================================

echo.
echo ================================================
echo   Criar Tarefa de Monitoramento - FFGYM
echo ================================================
echo.
echo Este script criara uma tarefa agendada no
echo Windows Task Scheduler para monitorar o
echo sistema a cada 5 minutos.
echo.
echo IMPORTANTE: Execute como Administrador!
echo.
pause

REM Verificar se está rodando como Admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Este script requer privilegios de Administrador!
    echo        Clique com botao direito e selecione "Executar como Administrador"
    pause
    exit /b 1
)

echo [INFO] Criando tarefa agendada...
echo.

REM Definir caminhos
set SCRIPT_PATH=%~dp0executar_monitor.bat
set TASK_NAME=FFGYM-Monitoramento-Sistema

REM Excluir tarefa existente (se houver)
schtasks /query /tn "%TASK_NAME%" >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Removendo tarefa existente...
    schtasks /delete /tn "%TASK_NAME%" /f
)

REM Criar nova tarefa
schtasks /create ^
    /tn "%TASK_NAME%" ^
    /tr "\"%SCRIPT_PATH%\"" ^
    /sc minute ^
    /mo 5 ^
    /st 08:00 ^
    /et 23:59 ^
    /ru "SYSTEM" ^
    /rl HIGHEST ^
    /f

if %errorlevel% equ 0 (
    echo.
    echo ================================================
    echo [OK] Tarefa criada com sucesso!
    echo ================================================
    echo.
    echo Detalhes:
    echo   Nome: %TASK_NAME%
    echo   Script: %SCRIPT_PATH%
    echo   Frequencia: A cada 5 minutos
    echo   Horario: 08:00 - 23:59 (todos os dias)
    echo   Usuario: SYSTEM
    echo.
    echo Para gerenciar:
    echo   1. Abra Task Scheduler (taskschd.msc)
    echo   2. Procure por "%TASK_NAME%"
    echo.
    echo Para testar agora:
    echo   schtasks /run /tn "%TASK_NAME%"
    echo.
) else (
    echo.
    echo [ERRO] Falha ao criar tarefa!
    echo        Codigo de erro: %errorlevel%
    echo.
)

pause
