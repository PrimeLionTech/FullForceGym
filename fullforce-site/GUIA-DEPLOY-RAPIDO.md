# ⚡ Guia de Deploy Rápido - 15 Minutos

## 🎯 Opção Mais Rápida: Netlify Drop

### Passo 1: Preparar Arquivos (5 min)

1. Abra a pasta: `C:\Users\Lion\Desktop\FFGYM\fullforce-site`
2. Verifique que existem os arquivos:
   - ✅ index.html
   - ✅ styles.css
   - ✅ netlify.toml
   - ✅ robots.txt

### Passo 2: Deploy no Netlify (5 min)

#### Via Interface Web (Drag & Drop):

1. **Acesse:** https://app.netlify.com/drop
2. **Arraste a pasta inteira** `fullforce-site`
3. **Aguarde upload** (30-60 segundos)
4. **✅ Site online!**

URL gerada: `https://random-name-123abc.netlify.app`

### Passo 3: Configurações Essenciais (5 min)

1. **Renomear Site:**
   - Site settings → General → Site details
   - Site name: `fullforceacademia-demo1`
   - Save
   - Nova URL: `https://fullforceacademia-demo1.netlify.app`

2. **Configurar Formulários:**
   - Forms → Enable form detection (já ativo)
   - Configure notificações por email

3. **SSL Automático:**
   - Já configurado ✅
   - Site acessível via HTTPS

---

## 🚀 Opção Profissional: Netlify CLI

### Instalação (Primeira vez)

```bash
# Instalar Node.js (se não tiver)
# Download: https://nodejs.org

# Instalar Netlify CLI
npm install -g netlify-cli

# Fazer login
netlify login
```

### Deploy

```bash
# Navegar para a pasta
cd C:\Users\Lion\Desktop\FFGYM\fullforce-site

# Deploy de teste (preview)
netlify deploy

# Selecionar:
# - Create & configure new site
# - Team: [sua equipe]
# - Site name: fullforceacademia-demo1
# - Publish directory: . (pasta atual)

# Deploy em produção
netlify deploy --prod
```

---

## 🔧 Após o Deploy - Checklist

### Testar Site (5 min)

- [ ] Abrir URL: `https://fullforceacademia-demo1.netlify.app`
- [ ] Verificar hero carrega
- [ ] Testar botão WhatsApp (abrir em celular)
- [ ] Enviar formulário de teste
- [ ] Verificar formulário foi recebido (Netlify → Forms)
- [ ] Testar em mobile (Chrome DevTools ou celular real)

### Configurar Domínio Próprio (Opcional - 10 min)

1. **No Netlify:**
   - Site settings → Domain management
   - Add custom domain
   - Digite: `academiafullforce.com.br`

2. **No Registro.br:**
   - DNS Settings
   - Adicionar registros fornecidos pelo Netlify
   - Aguardar propagação (até 48h)

---

## 📱 Testar Funcionalidades

### WhatsApp

```
1. Abrir site no celular
2. Clicar botão flutuante (canto inferior direito)
3. Deve abrir WhatsApp com mensagem pré-formatada
```

### Formulário

```
1. Preencher "Ganhe 1 Semana Grátis"
2. Enviar
3. Verificar em: Netlify Dashboard → Forms → Submissions
```

### Performance

```
1. Abrir: https://pagespeed.web.dev
2. Testar URL do site
3. Meta: >90 Mobile, >95 Desktop
```

---

## 🐛 Problemas Comuns

### Site não abre

**Sintoma:** URL retorna erro 404

**Solução:**
1. Verificar que `netlify.toml` está na raiz
2. Verificar que `publish = "."` está correto
3. Fazer redeploy: `netlify deploy --prod`

### Formulário não recebe submissões

**Sintoma:** Formulário envia mas não aparece no dashboard

**Solução:**
1. Verificar `data-netlify="true"` no `<form>`
2. Verificar `name="form-name"` está correto
3. Fazer redeploy (Netlify precisa detectar formulário)

### WhatsApp não abre

**Sintoma:** Botão não abre WhatsApp

**Solução:**
1. Testar em celular (não funciona bem no desktop)
2. Verificar formato: `https://wa.me/556699999999` (sem +)
3. Instalar WhatsApp se não tiver

### Imagens não carregam

**Sintoma:** Imagens aparecem quebradas

**Solução:**
1. Adicionar imagens na pasta `/images/`
2. Verificar paths: `/images/hero.jpg` (não `/C:/images/...`)
3. Fazer redeploy

---

## 📊 Métricas Pós-Deploy

### Google Analytics (15 min)

1. **Criar propriedade:**
   - https://analytics.google.com
   - Admin → Create Property
   - Nome: "Full Force Academia"
   - Website

2. **Copiar Measurement ID:**
   - Exemplo: `G-XXXXXXXXXX`

3. **Adicionar ao site:**
   - Editar `index.html` linha 388
   - Substituir `G-XXXXXXXXXX` pelo seu ID
   - Fazer redeploy

### Google Search Console (15 min)

1. **Adicionar propriedade:**
   - https://search.google.com/search-console
   - Add property → URL prefix
   - URL: `https://fullforceacademia-demo1.netlify.app`

2. **Verificar propriedade:**
   - Método: HTML tag
   - Copiar tag fornecido
   - Adicionar no `<head>` do index.html
   - Fazer redeploy
   - Clicar "Verify"

3. **Submeter sitemap:**
   - Sitemaps → Add new sitemap
   - URL: `https://fullforceacademia-demo1.netlify.app/sitemap.xml`
   - Submit

---

## ✅ Deploy Completo!

**Após estes passos você terá:**

- ✅ Site online com HTTPS
- ✅ URL personalizada
- ✅ Formulários funcionando
- ✅ WhatsApp integrado
- ✅ Analytics rastreando
- ✅ Search Console configurado

**Tempo total:** ~30-45 minutos

---

## 🎓 Próximos Passos

1. **Adicionar imagens reais** (ver INSTRUCOES-IMAGENS.md)
2. **Configurar Google My Business**
3. **Solicitar reviews** de alunos
4. **Criar conteúdo** (blog, depoimentos)
5. **Divulgar site** (redes sociais, WhatsApp)

---

**Precisa de ajuda?** Consulte README.md completo.
