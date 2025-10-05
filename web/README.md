# Dashboard Web - FFGYM

Dashboard web interativo para monitoramento do sistema de reativação WhatsApp.

## 🚀 Como usar

### Opção 1: Abrir diretamente no navegador (mais simples)

1. Navegue até `C:\Users\Lion\Desktop\FFGYM\web\`
2. Clique duas vezes em `dashboard.html`
3. Configure suas credenciais Supabase na primeira execução

### Opção 2: Servir via HTTP (recomendado)

```bash
# Navegue até a pasta web
cd C:\Users\Lion\Desktop\FFGYM\web

# Python 3
python -m http.server 8080

# Acesse no navegador
http://localhost:8080/dashboard.html
```

### Opção 3: Deploy em produção (Netlify/Vercel)

1. Faça upload da pasta `web/` para [Netlify](https://netlify.com) ou [Vercel](https://vercel.com)
2. Configure domínio personalizado (opcional)
3. Acesse de qualquer lugar

## ⚙️ Configuração Inicial

Na primeira vez que abrir o dashboard:

1. **URL do Supabase:**
   ```
   https://eiqzckhcmmfyddruaxdj.supabase.co
   ```

2. **Chave Anon do Supabase:**
   - Acesse: https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj/settings/api
   - Copie a chave `anon` (pública)
   - **NÃO use** a chave `service_role` (secreta)

3. Clique em "Salvar e Conectar"

As credenciais são salvas no `localStorage` do navegador e não são enviadas para nenhum servidor.

## 📊 Recursos

### Cards de Métricas
- **Total de Leads**: Base completa de contatos
- **Ativados**: Leads que já receberam mensagem WhatsApp
- **Pendentes**: Aguardando envio
- **Envios Hoje**: Total processado no dia atual

### Gráfico Interativo
- Visualização dos últimos 7 dias
- Sucessos vs. Falhas
- Exportação como imagem PNG

### Tabela de Envios
- 10 envios mais recentes
- Status em tempo real
- Nome, telefone, status, tentativas

### Auto-refresh
O dashboard atualiza automaticamente a cada 5 minutos.

## 🔒 Segurança

- **Chave Anon**: Use apenas a chave `anon` pública do Supabase
- **Row Level Security (RLS)**: Configure RLS no Supabase para proteção adicional
- **HTTPS**: Em produção, sempre use HTTPS
- **Credentials**: Armazenadas apenas no navegador (localStorage)

## 🛠️ Troubleshooting

### Dashboard não carrega dados

**Erro:** "Erro ao carregar dados: Failed to fetch"

**Soluções:**
1. Verifique se URL e chave Supabase estão corretos
2. Verifique se Supabase está online: https://status.supabase.com
3. Abra console do navegador (F12 > Console) para ver erros detalhados
4. Limpe cache e credenciais:
   ```javascript
   // Console do navegador (F12)
   localStorage.clear();
   location.reload();
   ```

### Gráfico não aparece

1. Verifique se há dados de envios no banco
2. Execute no Supabase SQL Editor:
   ```sql
   SELECT COUNT(*) FROM whatsapp_envios;
   ```
3. Se retornar 0, execute o script de envio primeiro

### CORS Error

Se estiver acessando via `file://` (duplo clique no arquivo):
- Alguns navegadores bloqueiam requests AJAX de arquivos locais
- **Solução**: Use servidor HTTP (Opção 2 acima)

## 📱 Responsividade

O dashboard é totalmente responsivo e funciona em:
- Desktop (Windows, Mac, Linux)
- Tablets
- Smartphones

## 🎨 Personalização

### Alterar cores

Edite as variáveis CSS no início do `<style>`:

```css
:root {
    --primary: #2563eb;        /* Azul principal */
    --success: #10b981;        /* Verde (sucessos) */
    --warning: #f59e0b;        /* Amarelo (avisos) */
    --danger: #ef4444;         /* Vermelho (erros) */
}
```

### Alterar intervalo de auto-refresh

No final do arquivo JavaScript:

```javascript
// Auto-refresh a cada 5 minutos (padrão)
setInterval(() => {
    loadDashboard();
}, 5 * 60 * 1000);  // Altere o valor aqui (em milissegundos)
```

### Adicionar mais queries

Consulte o arquivo `C:\Users\Lion\Desktop\FFGYM\supabase\dashboard_queries.sql` para queries prontas.

## 🔗 Links Úteis

- **Supabase Dashboard**: https://supabase.com/dashboard/project/eiqzckhcmmfyddruaxdj
- **Chart.js Docs**: https://www.chartjs.org/docs/
- **Guia de Monitoramento**: `../GUIA_MONITORAMENTO.md`

## 📝 Próximas Melhorias

- [ ] Adicionar filtro de data personalizado
- [ ] Exportar tabela para CSV/Excel
- [ ] Notificações push para alertas
- [ ] Tema escuro (dark mode)
- [ ] Gráfico de taxa de conversão
- [ ] Comparação período anterior

## 📞 Suporte

Para problemas ou dúvidas:
1. Consulte: `GUIA_MONITORAMENTO.md`
2. Verifique logs do navegador (F12 > Console)
3. Revise configuração do Supabase

---

**Versão:** 1.0
**Última atualização:** 2025-10-05
