# Como Trocar para WhatsApp da Cliente

## 🎯 Resumo

Você acabou de **desconectar seu WhatsApp** do sistema. Agora precisa conectar o **WhatsApp da cliente**.

---

## 📱 Método 1: Via Railway (RECOMENDADO)

**Mais fácil e visual**

### Passo a Passo:

1. **Acesse Railway**
   - URL: https://railway.app
   - Faça login
   - Abra seu projeto (lionalpha)

2. **Abra o serviço WAHA**
   - Clique no card do WAHA

3. **Vá em Logs**
   - Aba superior: **Logs**

4. **Reinicie o container**
   - Botão **"Restart"** (canto superior direito)
   - Aguarde 20-30 segundos

5. **QR Code aparecerá nos logs**
   - Procure por um bloco de texto ASCII (caracteres █ formando quadrado)
   - Esse é o QR Code

6. **Escaneie com WhatsApp da Cliente**
   - WhatsApp → **Aparelhos Conectados**
   - **"Conectar um aparelho"**
   - Escanear o QR Code da tela do Railway

7. **Pronto!**
   - Quando conectar, o status mudará para `WORKING`
   - O número da cliente aparecerá nos logs

---

## 💻 Método 2: Via Script Python

**Alternativa automática**

### Executar:

```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
conectar_whatsapp.bat
```

**Ou:**

```bash
python conectar_whatsapp.py
```

### O script vai:

1. Verificar se já existe conexão
2. Desconectar se necessário
3. Criar nova sessão
4. Tentar obter QR Code via API
5. Aguardar escaneamento

**IMPORTANTE:** Se o QR Code não aparecer no script, use o **Método 1** (Railway).

---

## ✅ Verificar se Conectou

Após escanear, execute:

```bash
curl https://lionalpha.up.railway.app/api/sessions
```

**Resposta esperada:**

```json
[{
  "name": "default",
  "status": "WORKING",
  "me": {
    "id": "55669XXXXXXXX@c.us",
    "pushName": "Nome da Cliente"
  }
}]
```

---

## 🔄 Para Voltar para seu WhatsApp

Repita o mesmo processo, mas escaneie com **seu celular**.

---

## ⚠️ Troubleshooting

### QR Code não aparece no script
➜ Use o **Método 1** (Railway Logs)

### QR Code expirou
➜ Reinicie o container novamente no Railway

### Aparece "Session not found"
➜ Aguarde 1 minuto e tente novamente (container reiniciando)

### WhatsApp desconecta sozinho
➜ Normal se o celular ficar offline. Reconecte escaneando novo QR Code.

---

## 📊 Status Atual

```
✅ Sessão anterior: DESCONECTADA
⏳ Próximo passo: Conectar WhatsApp da cliente
```

**Railway URL:** https://lionalpha.up.railway.app
**Sessão:** default

---

## 🎬 Pronto para Produção

Depois de conectar o WhatsApp da cliente:

1. **Teste envio**: `python enviar_teste_para_mim.py` (altere número)
2. **Processamento**: `python processar_inativos.py`
3. **Envio diário**: `python enviar_diario.py`

**Sistema ficará 100% na nuvem** (Railway + Supabase).
