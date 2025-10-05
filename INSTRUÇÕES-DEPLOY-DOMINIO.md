# 🚀 DEPLOY: academiafullforce.com.br

## PASSO 1: Deploy no Netlify (5 minutos)

### Opção A: Netlify Drop (RECOMENDADO) ⭐

1. **Abra seu navegador** e acesse:
   ```
   https://app.netlify.com/drop
   ```

2. **Localize a pasta de deploy:**
   ```
   C:\Users\Lion\Desktop\FFGYM\fullforce-site-deploy
   ```

3. **Arraste a pasta inteira** para a área de drop no navegador

4. **Aguarde o upload** (1-2 minutos para 49MB)

5. **Copie a URL temporária** gerada (ex: `https://nome-aleatorio.netlify.app`)

### Opção B: Netlify CLI

```bash
cd C:\Users\Lion\Desktop\FFGYM\fullforce-site-deploy
netlify login
netlify deploy --prod
```

---

## PASSO 2: Configurar Domínio academiafullforce.com.br

### 2.1. No Netlify Dashboard

1. Após o deploy, acesse: https://app.netlify.com

2. Clique no site que acabou de criar

3. Vá em: **"Domain settings"** → **"Add custom domain"**

4. Digite: `academiafullforce.com.br`

5. Clique em **"Verify"** e depois **"Add domain"**

6. O Netlify vai mostrar instruções de DNS. **Copie os registros DNS.**

### 2.2. Configurar DNS (no Registro.br ou provedor de domínio)

#### Se o domínio está no Registro.br:

1. Acesse: https://registro.br/

2. Login → Meus Domínios → `academiafullforce.com.br`

3. Vá em **"Alterar servidores DNS"** ou **"Editar Zona"**

4. Adicione os seguintes registros:

**OPÇÃO A: Usando Name Servers do Netlify (Recomendado)**
```
Name Server 1: dns1.p01.nsone.net
Name Server 2: dns2.p01.nsone.net
Name Server 3: dns3.p01.nsone.net
Name Server 4: dns4.p01.nsone.net
```

**OPÇÃO B: Usando registros DNS diretos**
```
Tipo: A
Host: @
Valor: 75.2.60.5

Tipo: CNAME
Host: www
Valor: [seu-site].netlify.app
```

5. **Salve as alterações**

6. **Aguarde propagação DNS** (pode levar de 5 minutos até 48h, geralmente 15-30 min)

### 2.3. Ativar HTTPS no Netlify

1. Volte ao Netlify Dashboard → Seu site

2. Vá em: **"Domain settings"** → **"HTTPS"**

3. Clique em **"Verify DNS configuration"**

4. Quando DNS estiver correto, clique em **"Provision certificate"**

5. HTTPS será ativado automaticamente (grátis via Let's Encrypt)

---

## PASSO 3: Verificar Site no Ar

### Testes Essenciais:

✅ **Acesso ao domínio:**
```
http://academiafullforce.com.br
https://academiafullforce.com.br
https://www.academiafullforce.com.br
```

✅ **Funcionalidades:**
- [ ] Site carrega corretamente
- [ ] Imagens aparecem
- [ ] Galeria funciona
- [ ] Botão WhatsApp abre (66) 9910-0808
- [ ] Formulário de leads envia dados
- [ ] Site responsivo no celular

---

## 🔧 Troubleshooting

### Site não carrega após configurar domínio:

**Causa:** DNS ainda não propagou
**Solução:** Aguarde 30 minutos e teste novamente

**Verificar DNS:**
```bash
nslookup academiafullforce.com.br
```

### Erro "DNS_PROBE_FINISHED_NXDOMAIN":

**Causa:** Domínio não configurado ou DNS incorreto
**Solução:**
1. Verifique se os Name Servers estão corretos no Registro.br
2. Aguarde propagação (até 48h, geralmente 15-30 min)

### Imagens não carregam:

**Causa:** Paths incorretos
**Solução:** Verificar se pasta `assets/images` foi incluída no deploy

### HTTPS com erro:

**Causa:** Certificado ainda sendo provisionado
**Solução:** Aguarde 5-10 minutos após DNS configurado

---

## 📋 Checklist Final

- [ ] Site deployado no Netlify
- [ ] URL temporária funcionando
- [ ] Domínio academiafullforce.com.br configurado
- [ ] DNS propagado (verificar com nslookup)
- [ ] HTTPS ativo (cadeado verde no navegador)
- [ ] Redirecionamento www → non-www funcionando
- [ ] WhatsApp abrindo corretamente: (66) 9910-0808
- [ ] Formulário de leads testado
- [ ] Site responsivo testado em celular

---

## 🎯 Comandos Úteis

### Verificar DNS:
```bash
nslookup academiafullforce.com.br
dig academiafullforce.com.br
```

### Testar HTTPS:
```bash
curl -I https://academiafullforce.com.br
```

### Limpar cache DNS local:
```bash
ipconfig /flushdns
```

---

## 📞 Informações do Site

- **WhatsApp:** (66) 9910-0808
- **Horário:** 04h30 às 21h (sem intervalo)
- **Localização:** Matupá - MT
- **Alunos Ativos:** +700

---

## 🆘 Suporte

**Netlify:**
- Docs: https://docs.netlify.com/domains-https/custom-domains/
- Support: https://www.netlify.com/support/

**Registro.br:**
- Suporte: https://registro.br/suporte/
- Telefone: 0800 940 0000

---

**🤖 Generated with Claude Code**
**📅 Data: 05/10/2025**
