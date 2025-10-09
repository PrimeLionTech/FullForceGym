@echo off
chcp 65001 > nul
cd /d "%~dp0"

echo ============================================================
echo   CONECTAR WHATSAPP DA CLIENTE
echo ============================================================
echo.

python conectar_whatsapp.py

echo.
echo ============================================================
pause
