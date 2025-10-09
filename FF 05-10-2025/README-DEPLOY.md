# 🚀 Deploy Full Force Academia - Netlify

## Opção 1: Netlify Drop (MAIS FÁCIL - Recomendado) ⭐

1. Acesse: **https://app.netlify.com/drop**
2. **Arraste esta pasta inteira** para o site
3. Aguarde 1-2 minutos
4. Copie a URL gerada (ex: `https://fullforce-academia.netlify.app`)
5. Site no ar! 🎉

## Opção 2: Netlify CLI

```bash
cd ~/Desktop/FFGYM/fullforce-site-deploy
netlify deploy --prod --dir=.
```

## Opção 3: GitHub + Netlify (Deploy Contínuo)

### 3.1. Criar Repositório no GitHub

```bash
cd ~/Desktop/FFGYM/website-fullforce
git remote add origin https://github.com/SEU-USUARIO/fullforce-academia.git
git push -u origin master
```

### 3.2. Conectar no Netlify

1. Acesse: https://app.netlify.com
2. Clique em "Add new site" → "Import an existing project"
3. Escolha "GitHub"
4. Selecione o repositório `fullforce-academia`
5. Configurações:
   - **Build command**: (deixe vazio)
   - **Publish directory**: `.`
6. Clique em "Deploy site"

## 📋 Checklist Pós-Deploy

- [ ] Site acessível na URL do Netlify
- [ ] Imagens carregando corretamente
- [ ] Formulário de leads funcionando
- [ ] WhatsApp abrindo ao clicar nos botões
- [ ] Site responsivo (testar no celular)
- [ ] Galeria de fotos exibindo

## 🎯 Configurações Opcionais

### Domínio Personalizado

1. Netlify Dashboard → Site Settings → Domain Management
2. Add custom domain: `fullforceacademia.com.br`
3. Seguir instruções de configuração DNS

### HTTPS / SSL

- Ativa automaticamente pelo Netlify (grátis)

### Analytics

Adicionar no `index.html` antes de `</head>`:

```html
<!-- Google Analytics -->
<script async src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'GA_MEASUREMENT_ID');
</script>
```

## 📊 Estrutura do Site

```
fullforce-site-deploy/
├── index.html              # Página principal
├── css/
│   └── styles.css          # Estilos
├── js/
│   └── main.js             # JavaScript (WhatsApp, formulário)
├── assets/
│   └── images/             # 96 imagens otimizadas (16 originais × 6 versões)
├── netlify.toml            # Configuração Netlify
├── _headers                # Headers de segurança
├── _redirects              # Redirecionamentos
└── robots.txt              # SEO

Total: ~49MB
```

## 🔧 Troubleshooting

**Imagens não carregam:**
- Verificar se pasta `assets/images` está completa
- Checar paths no HTML (devem ser `assets/images/fullforce-XX-YY.jpg`)

**Formulário não funciona:**
- Verificar credenciais do Supabase em `js/main.js`
- Atualizar `CONFIG.supabaseKey` e `CONFIG.supabaseUrl`

**WhatsApp não abre:**
- Número configurado: (66) 9910-0808
- Verificar se está no formato correto no `js/main.js`

## 📞 Suporte

- Documentação Netlify: https://docs.netlify.com
- Status Netlify: https://status.netlify.com

---

**Desenvolvido para Full Force Academia - Matupá/MT**
🤖 Generated with Claude Code
