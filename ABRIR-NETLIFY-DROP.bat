@echo off
echo.
echo ════════════════════════════════════════════════════════════
echo    🚀 DEPLOY FULL FORCE ACADEMIA
echo ════════════════════════════════════════════════════════════
echo.
echo Abrindo Netlify Drop no navegador...
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo 📋 INSTRUÇÕES:
echo.
echo 1. O navegador vai abrir com o Netlify Drop
echo 2. Arraste a pasta "fullforce-site-deploy" para o navegador
echo 3. Aguarde o upload (1-2 minutos)
echo 4. Copie a URL gerada
echo 5. Configure o domínio academiafullforce.com.br
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo 📁 Pasta para arrastar:
echo.
echo    C:\Users\Lion\Desktop\FFGYM\fullforce-site-deploy
echo.
echo ════════════════════════════════════════════════════════════
echo.

REM Abrir Netlify Drop no navegador
start https://app.netlify.com/drop

echo.
echo ✅ Navegador aberto!
echo.
echo Próximos passos após o deploy:
echo.
echo 1. Site deployado → Copie a URL
echo 2. Vá em Domain Settings → Add custom domain
echo 3. Digite: academiafullforce.com.br
echo 4. Configure DNS no Registro.br (veja INSTRUÇÕES-DEPLOY-DOMINIO.md)
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo 📖 Instruções completas:
echo    C:\Users\Lion\Desktop\FFGYM\INSTRUÇÕES-DEPLOY-DOMINIO.md
echo.
echo ════════════════════════════════════════════════════════════
echo.

REM Abrir pasta de deploy no Explorer
start "" "%CD%\fullforce-site-deploy"

echo.
echo ✅ Pasta de deploy aberta no Explorer!
echo.
echo Agora arraste a pasta "fullforce-site-deploy" para o navegador
echo.
pause
