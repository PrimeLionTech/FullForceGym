@echo off
echo.
echo ════════════════════════════════════════════════════════════
echo    🚀 DEPLOY FULL FORCE ACADEMIA - NETLIFY
echo ════════════════════════════════════════════════════════════
echo.
echo Site: Full Force Academia - Matupá-MT
echo Pasta: %cd%
echo Data/Hora: %date% %time%
echo.
echo ════════════════════════════════════════════════════════════
echo.

echo 📦 Preparando arquivos para deploy...
echo.

REM Criar pasta de deploy sem node_modules
if exist "deploy-temp" rmdir /s /q deploy-temp
mkdir deploy-temp

echo ✅ Copiando arquivos...
xcopy /E /I /Y /EXCLUDE:deploy-exclude.txt . deploy-temp

echo.
echo ════════════════════════════════════════════════════════════
echo.
echo 🌐 OPÇÕES DE DEPLOY:
echo.
echo 1. NETLIFY DROP (Recomendado - Mais Fácil):
echo    - Acesse: https://app.netlify.com/drop
echo    - Arraste a pasta "deploy-temp" para o site
echo    - Pronto! Seu site estará no ar
echo.
echo 2. NETLIFY CLI:
echo    Execute: netlify deploy --prod --dir=deploy-temp
echo.
echo 3. GITHUB + NETLIFY (Automático):
echo    - Crie repositório no GitHub
echo    - Push: git push origin master
echo    - Conecte no Netlify: https://app.netlify.com
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo 📊 ARQUIVOS PRONTOS PARA DEPLOY:
dir deploy-temp
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo ✅ Pasta deploy-temp criada com sucesso!
echo.
echo Próximos passos:
echo 1. Acesse https://app.netlify.com/drop
echo 2. Arraste a pasta "deploy-temp" completa
echo 3. Aguarde o deploy (1-2 minutos)
echo 4. Copie a URL gerada pelo Netlify
echo 5. Configure domínio personalizado (opcional)
echo.
echo ════════════════════════════════════════════════════════════
echo.

pause
