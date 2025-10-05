# FAQ - Perguntas Frequentes

Respostas completas para as duvidas mais comuns sobre o sistema FFGYM WhatsApp Reativacao.

## Indice

- [Configuracao Inicial](#configuracao-inicial)
- [Uso Diario](#uso-diario)
- [Troubleshooting](#troubleshooting)
- [LGPD e Conformidade](#lgpd-e-conformidade)
- [Custos e Limites](#custos-e-limites)
- [Personalizacao](#personalizacao)
- [Integracao](#integracao)
- [Performance](#performance)

---

## Configuracao Inicial

### 1. Preciso pagar por algum servico?

**Nao!** Todos os servicos tem planos gratuitos generosos:

- **Supabase**: 500 MB de banco + 2 GB de transferencia/mes (gratuito para sempre)
- **Railway**: $5 de credito gratuito/mes (suficiente para WAHA com uso moderado)
- **WAHA**: Open-source, sem custo de licenca
- **Python**: Gratuito e open-source

**Estimativa de custo mensal**: $0-5 USD (Railway pode cobrar apos credito gratuito)

### 2. Posso usar com WhatsApp pessoal ou precisa ser Business?

**Resposta**: Tecnicamente funciona com ambos, MAS:

- ✅ **Recomendado**: WhatsApp Business (melhor para empresas, aparece como negocio)
- ⚠️ **Nao recomendado**: WhatsApp pessoal (risco de bloqueio por automacao)

**Importante**: A API oficial do WhatsApp Business (paga) e diferente. Estamos usando WAHA que conecta via WhatsApp Web, que e gratuito.

### 3. Quanto tempo leva para configurar tudo?

**Tempo estimado**:
- Setup rapido (seguindo checklist): **15-20 minutos**
- Setup completo (com testes): **30-45 minutos**
- Primeiro para usuarios nao-tecnicos: **1-2 horas**

**Quebra por etapa**:
1. Supabase setup: 5 min
2. Railway + WAHA: 10 min (incluindo scan QR Code)
3. Python + dependencias: 5 min
4. Processar Excel e inserir dados: 5 min
5. Teste de envio: 5 min
6. Automacao (Task Scheduler): 5 min

### 4. Preciso saber programar?

**Nao necessariamente!**

**O que voce NAO precisa saber**:
- Escrever codigo Python do zero
- Criar banco de dados complexo
- Configurar servidores

**O que ajuda**:
- Copiar/colar comandos no terminal
- Editar arquivo de configuracao (.env)
- Executar SQL no Supabase (copiar/colar)

**Nivel recomendado**: Usuario intermediario de computador (sabe instalar programas, usar terminal basico)

### 5. Funciona no Mac ou Linux?

**Sim!** O sistema e multiplataforma.

**Diferencas por plataforma**:

| Recurso | Windows | Mac/Linux |
|---------|---------|-----------|
| Scripts Python | ✅ Identico | ✅ Identico |
| Supabase/Railway | ✅ Identico | ✅ Identico |
| Automacao | Task Scheduler | `cron` |
| Instalacao Python | `python` | `python3` |

**Automacao no Mac/Linux**:
```bash
# Adicionar ao crontab
crontab -e

# Adicionar linha (executa diariamente as 9h)
0 9 * * * cd /caminho/scripts && python3 enviar_diario.py
```

### 6. Posso usar com multiplos numeros de WhatsApp?

**Sim!** WAHA suporta multiplas sessoes.

**Como configurar**:
1. No Railway, criar variavel de ambiente `WAHA_SESSIONS=sessao1,sessao2`
2. Escanear QR Code para cada sessao (diferentes numeros)
3. No script Python, especificar sessao:
```python
"session": "sessao1"  # ou "sessao2"
```

**Caso de uso**: Separar envios por unidade da academia ou tipo de campanha.

---

## Uso Diario

### 7. Como adiciono novos alunos inativos?

**Processo**:
1. Atualizar arquivo Excel com novos alunos
2. Executar `processar_inativos.py`
3. Copiar SQL gerado e executar no Supabase

**Ou via SQL direto**:
```sql
INSERT INTO leads (nome, telefone, email, consentido, origem_consentimento)
VALUES ('Novo Aluno', '+5565999999999', 'aluno@email.com', true, 'manual');
```

### 8. Posso enviar mais de 30 mensagens por dia?

**Sim**, mas com cuidado!

**Como aumentar limite**:
```bash
# No arquivo .env
LIMITE_DIARIO=50  # Era 30
```

**⚠️ Avisos**:
- WhatsApp pode banir numeros que enviam spam
- Recomendado: Maximo 50-100 mensagens/dia
- Adicionar delay entre mensagens (ja configurado: 2s)
- Monitorar taxa de bloqueio

**Sinais de alerta**:
- Muitas mensagens nao entregues
- Contatos reportando spam
- WhatsApp pedindo verificacao frequente

### 9. Como sei se as mensagens foram entregues?

**Verificar no banco de dados**:
```sql
-- Taxa de sucesso hoje
SELECT
    COUNT(*) FILTER (WHERE status_envio = 'sucesso') as enviados,
    COUNT(*) FILTER (WHERE status_envio = 'falha') as falhas,
    ROUND(COUNT(*) FILTER (WHERE status_envio = 'sucesso') * 100.0 / COUNT(*), 2) as taxa_sucesso
FROM whatsapp_envios
WHERE DATE(enviado_em) = CURRENT_DATE;
```

**Status possiveis**:
- `sucesso`: WAHA confirmou envio (mas nao garante leitura)
- `falha`: Erro ao enviar (numero invalido, WAHA offline, etc)

**Nota**: Sistema nao rastreia se mensagem foi lida (isso requer API oficial paga).

### 10. E se eu esquecer de rodar o script um dia?

**Nao ha problema!** O sistema e idempotente.

**O que acontece**:
- Leads continuam marcados como `whatsapp_ativado=false`
- Proxima execucao pega os pendentes (incluindo de dias anteriores)
- Limite diario e respeitado (ex: envia 30, nao 60)

**Para enviar acumulado de varios dias**:
```bash
# Executar manualmente varias vezes no mesmo dia
python enviar_diario.py  # 1a execucao: 30 leads
python enviar_diario.py  # 2a execucao: mais 30 leads
```

### 11. Como personalizar a mensagem enviada?

**Editar arquivo `enviar_diario.py`**:
```python
MENSAGEM_TEMPLATE = """Ola {nome}! 👋

Sentimos sua falta na FFGYM!

[SEU TEXTO PERSONALIZADO AQUI]

Para cancelar, responda PARAR.
Autorizado em {data_consentimento}."""
```

**Variaveis disponiveis**:
- `{nome}`: Nome do lead
- `{data_consentimento}`: Data que autorizou
- `{email}`: Email (se disponivel)

**Dicas**:
- Use emojis para chamar atencao
- Seja breve (maximo 500 caracteres)
- Sempre inclua opcao de opt-out
- Sempre mencione data de consentimento (LGPD)

### 12. Posso agendar envios em horarios diferentes?

**Sim!**

**Windows Task Scheduler**:
1. Criar multiplas tarefas com horarios diferentes
2. Exemplo: 9h (30 leads), 14h (mais 30 leads)

**Ou via script Python**:
```python
# Modificar enviar_diario.py
from datetime import datetime

hora_atual = datetime.now().hour

if hora_atual == 9:
    LIMITE = 30
elif hora_atual == 14:
    LIMITE = 20
```

---

## Troubleshooting

### 13. WAHA desconectou e nao reconecta. O que fazer?

**Procedimento de recuperacao**:

1. **Forcar restart no Railway**:
   - Dashboard > Deployments > ... > Restart

2. **Verificar logs para QR Code**:
   - Logs > Procurar ASCII art com QR

3. **Se QR nao aparece, deletar sessao**:
```bash
curl -X DELETE https://seu-waha.railway.app/api/sessions/default
```

4. **Aguardar 30s e verificar logs novamente**

5. **Escanear QR Code** com WhatsApp Business

6. **Validar sessao**:
```bash
curl https://seu-waha.railway.app/api/sessions
# Deve retornar: [{"name":"default","status":"WORKING"}]
```

### 14. Numeros estao salvando errado no banco. Como corrigir?

**Identificar problemas**:
```sql
SELECT telefone FROM leads
WHERE telefone NOT LIKE '+55%'
   OR LENGTH(telefone) NOT BETWEEN 13 AND 14;
```

**Corrigir em lote**:
```sql
-- Remover caracteres nao-numericos
UPDATE leads
SET telefone = REGEXP_REPLACE(telefone, '[^0-9]', '', 'g');

-- Adicionar +55 se ausente
UPDATE leads
SET telefone = '+55' || telefone
WHERE telefone NOT LIKE '+%';

-- Re-executar trigger de normalizacao
UPDATE leads SET telefone = normalize_telefone(telefone);
```

### 15. Script da erro "Unauthorized" no Supabase. Por que?

**Causas comuns**:

1. **Usando anon key ao inves de service_role**:
   - ❌ Errado: Copiar "anon public" key
   - ✅ Correto: Copiar "service_role" key (revelar secret)

2. **Espacos ou quebras de linha na chave**:
```bash
# Verificar arquivo .env
type .env | findstr SUPABASE_SERVICE_ROLE

# Se tiver quebras de linha, corrigir
SUPABASE_SERVICE_ROLE=eyJhbGciOi...  # Tudo em uma linha!
```

3. **RLS bloqueando acesso**:
```sql
-- Verificar se RLS esta habilitado
SELECT tablename, rowsecurity FROM pg_tables
WHERE tablename = 'leads';

-- Se rowsecurity = true, criar policy
CREATE POLICY "service_role_all" ON leads
FOR ALL TO service_role USING (true);
```

### 16. Mensagens nao estao sendo enviadas mas script nao da erro. O que checar?

**Checklist de diagnostico**:

1. **Verificar se ha leads pendentes**:
```sql
SELECT COUNT(*) FROM leads_para_ativar;
-- Se retornar 0, nenhum lead elegivel
```

2. **Verificar view leads_para_ativar**:
```sql
-- Filtros aplicados:
-- consentido = true
-- opt_out = false
-- whatsapp_ativado = false
```

3. **Checar limite diario**:
```bash
# Arquivo .env
LIMITE_DIARIO=30
```

4. **Executar script com logs detalhados**:
```bash
python enviar_diario.py --verbose  # Se implementado
# Ou adicionar prints ao codigo
```

5. **Verificar logs em whatsapp_envios**:
```sql
SELECT * FROM whatsapp_envios
WHERE DATE(enviado_em) = CURRENT_DATE;
-- Se vazio, script nao esta chegando ao envio
```

---

## LGPD e Conformidade

### 17. Como garantir que estou em conformidade com LGPD?

**Checklist LGPD**:

- [x] **Consentimento explicito**: Campo `consentido` + checkbox no formulario
- [x] **Registro de consentimento**: `data_consentimento` + `origem_consentimento`
- [x] **Opt-out facil**: Funcao `opt_out_lead()` + resposta "PARAR"
- [x] **Auditoria**: Tabela `whatsapp_envios` registra todos os envios
- [x] **Retencao limitada**: `data_exclusao_programada` (30 dias apos opt-out)
- [x] **Finalidade especifica**: Mensagens apenas para reativacao
- [x] **Minimizacao de dados**: Somente nome, telefone, email

**Texto de consentimento recomendado**:
```
[ ] Autorizo o recebimento de mensagens via WhatsApp para fins de
    reativacao e comunicacoes relacionadas a FFGYM.

    Estou ciente de que posso cancelar a qualquer momento respondendo
    "PARAR" ou enviando email para privacidade@ffgym.com.

    Li e aceito a Politica de Privacidade.
```

### 18. Aluno pediu para cancelar. Como processar?

**Procedimento**:

1. **Via SQL (imediato)**:
```sql
SELECT opt_out_lead('+5565999999999');
```

2. **Verificar opt-out aplicado**:
```sql
SELECT nome, opt_out, data_opt_out, data_exclusao_programada
FROM leads WHERE telefone = '+5565999999999';
```

3. **Enviar confirmacao** (manual via WhatsApp):
```
"Voce foi removido da lista de envios.
Seus dados serao excluidos em 30 dias.
Obrigado!"
```

4. **Aguardar 30 dias** ou excluir imediatamente:
```sql
-- Exclusao imediata (se solicitado)
DELETE FROM leads WHERE telefone = '+5565999999999';
```

### 19. Preciso ter um DPO (Encarregado de Dados)?

**Depende do tamanho da operacao**:

- **Pequena academia (< 500 leads)**: Nao e obrigatorio, mas recomendado ter responsavel
- **Media/Grande (> 500 leads)**: Sim, LGPD exige DPO ou encarregado designado

**Responsabilidades do DPO**:
- Atender solicitacoes de titulares (acesso, correcao, exclusao)
- Manter documentacao (ROPA - Registro de Atividades)
- Orientar equipe sobre LGPD
- Interface com ANPD (Autoridade Nacional)

**Contato recomendado**:
```
E-mail: privacidade@ffgym.com ou dpo@ffgym.com
Telefone: (65) XXXXX-XXXX
```

### 20. Como exportar dados de um aluno (direito a portabilidade)?

**Exportar em JSON**:
```sql
SELECT row_to_json(resultado)
FROM (
    SELECT
        l.id,
        l.nome,
        l.telefone,
        l.email,
        l.consentido,
        l.data_consentimento,
        l.origem_consentimento,
        l.created_at,
        (
            SELECT json_agg(envio)
            FROM (
                SELECT mensagem_enviada, status_envio, enviado_em
                FROM whatsapp_envios
                WHERE lead_id = l.id
                ORDER BY enviado_em DESC
            ) envio
        ) as historico_envios
    FROM leads l
    WHERE l.telefone = '+5565999999999'
) resultado;
```

**Resultado exemplo**:
```json
{
  "id": "uuid-123",
  "nome": "Joao Silva",
  "telefone": "+5565999999999",
  "email": "joao@email.com",
  "consentido": true,
  "data_consentimento": "2025-10-01T10:30:00Z",
  "origem_consentimento": "formulario_site",
  "created_at": "2025-10-01T10:30:00Z",
  "historico_envios": [
    {
      "mensagem_enviada": "Ola Joao...",
      "status_envio": "sucesso",
      "enviado_em": "2025-10-05T09:12:00Z"
    }
  ]
}
```

---

## Custos e Limites

### 21. Quanto custa rodar o sistema por mes?

**Quebra de custos**:

| Servico | Plano | Custo |
|---------|-------|-------|
| Supabase | Free tier | $0 |
| Railway | Free tier ($5 credito) | $0-5 |
| WAHA | Open-source | $0 |
| Python | Open-source | $0 |
| **Total** | | **$0-5/mes** |

**Railway pode cobrar se**:
- Uso > $5/mes (CPU/memoria constante)
- Transferencia de dados > limite gratuito

**Estimativa de uso Railway**:
- WAHA container: ~200-300 MB RAM
- CPU: Minimo (spikes apenas durante envios)
- Transferencia: ~500 MB/mes (30 msgs/dia)

**Resultado**: Geralmente fica dentro do $5 gratuito.

### 22. Quantas mensagens posso enviar por dia sem ser bloqueado?

**Recomendacoes por tipo de conta**:

| Tipo de Conta | Limite Seguro/Dia | Limite Maximo/Dia |
|---------------|-------------------|-------------------|
| WhatsApp novo | 20-30 | 50 |
| WhatsApp estabelecido (>6 meses) | 50-100 | 200 |
| WhatsApp Business verificado | 100-200 | 500+ |

**Fatores que influenciam**:
- Idade da conta WhatsApp
- Historico de uso (nunca foi banido?)
- Taxa de resposta dos destinatarios
- Taxa de bloqueio (usuarios bloqueando seu numero)

**Boas praticas**:
- Comecar com 20-30/dia por 1 semana
- Aumentar gradualmente (+10/dia por semana)
- Monitorar taxa de entrega
- Adicionar delay de 3-5s entre mensagens

### 23. Posso usar o plano gratuito do Supabase para sempre?

**Sim!** Limites do plano gratuito:

- 500 MB de banco de dados
- 2 GB de transferencia/mes
- 50.000 usuarios mensais ativos (MAU)

**Estimativa de uso**:
- 10.000 leads = ~5 MB (muito abaixo do limite)
- 1.000 envios/mes = ~100 KB de transferencia
- Consultas diarias = ~10 KB/dia

**Conclusao**: Plano gratuito e mais que suficiente para maioria das academias.

**Quando considerar upgrade ($25/mes)**:
- > 100.000 leads
- Multiplas academias compartilhando banco
- Backup point-in-time recovery necessario

---

## Personalizacao

### 24. Posso adicionar campos personalizados aos leads?

**Sim!** Modificar schema do banco.

**Exemplo: Adicionar "plano" e "data_cancelamento"**:
```sql
ALTER TABLE leads
ADD COLUMN plano TEXT,
ADD COLUMN data_cancelamento DATE;

-- Atualizar leads existentes
UPDATE leads SET plano = 'mensal' WHERE id IN (...);
```

**Usar no script Python**:
```python
# Modificar query em enviar_diario.py
leads = supabase.table("leads_para_ativar").select("*").execute()

for lead in leads.data:
    plano = lead.get("plano", "padrao")
    mensagem = f"Ola {lead['nome']}! Seu plano {plano} esta com desconto..."
```

### 25. Posso enviar mensagens com imagem ou PDF?

**Sim**, mas WAHA precisa de endpoint diferente.

**Enviar imagem**:
```python
import requests

# Upload imagem para servidor publico (ex: Cloudinary, ImgBB)
image_url = "https://exemplo.com/promocao.jpg"

response = requests.post(
    f"{WAHA_BASE_URL}/api/sendImage",
    json={
        "chatId": chat_id,
        "file": {"url": image_url},
        "caption": "Confira nossa promocao!",
        "session": "default"
    }
)
```

**Enviar PDF**:
```python
response = requests.post(
    f"{WAHA_BASE_URL}/api/sendFile",
    json={
        "chatId": chat_id,
        "file": {"url": "https://exemplo.com/contrato.pdf"},
        "filename": "Contrato_Reativacao.pdf",
        "session": "default"
    }
)
```

**Nota**: Arquivos devem estar hospedados publicamente (nao local).

### 26. Como criar segmentacoes (ex: enviar apenas para mulheres ou plano X)?

**Modificar view `leads_para_ativar`**:
```sql
-- Exemplo: Adicionar filtro de genero
CREATE OR REPLACE VIEW leads_para_ativar AS
SELECT *
FROM leads
WHERE
    consentido = true
    AND opt_out = false
    AND whatsapp_ativado = false
    AND genero = 'feminino'  -- Novo filtro
LIMIT 30;
```

**Ou criar multiplas views**:
```sql
-- View para plano premium
CREATE VIEW leads_premium AS
SELECT * FROM leads
WHERE consentido = true
  AND opt_out = false
  AND whatsapp_ativado = false
  AND plano = 'premium'
LIMIT 30;

-- View para plano basico
CREATE VIEW leads_basico AS
SELECT * FROM leads
WHERE consentido = true
  AND opt_out = false
  AND whatsapp_ativado = false
  AND plano = 'basico'
LIMIT 30;
```

**Modificar script Python**:
```python
# enviar_diario.py
leads = supabase.table("leads_premium").select("*").execute()
```

---

## Integracao

### 27. Posso integrar com meu sistema de gestao de academia?

**Sim!** Varias formas:

**Opcao 1: Exportar/Importar Excel**
- Sistema exporta alunos inativos
- `processar_inativos.py` importa para Supabase

**Opcao 2: API REST do Supabase**
```javascript
// Exemplo: Node.js no seu sistema
const { createClient } = require('@supabase/supabase-js');
const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE);

// Adicionar lead programaticamente
await supabase.from('leads').insert({
    nome: 'Novo Aluno',
    telefone: '+5565999999999',
    consentido: true,
    origem_consentimento: 'sistema_interno'
});
```

**Opcao 3: Webhooks**
- Seu sistema envia POST quando aluno cancela
- Endpoint recebe e insere no Supabase

**Opcao 4: Sincronizacao automatica**
- Usar n8n para buscar dados periodicamente
- Workflow: Sistema -> n8n -> Supabase

### 28. Como integrar com n8n para workflows complexos?

**Exemplo de workflow n8n**:

1. **Trigger**: Schedule (diariamente 9h)
2. **Node**: Supabase (buscar leads_para_ativar)
3. **Node**: HTTP Request (enviar via WAHA)
4. **Node**: Supabase (atualizar whatsapp_ativado)
5. **Node**: Gmail (enviar relatorio para gestor)

**Vantagens do n8n**:
- Interface visual (no-code)
- Condicoes complexas (if/else)
- Multiplas integ racoes (email, Slack, Sheets, etc)

**Desvantagens**:
- Precisa rodar container Docker 24/7
- Consome mais recursos que script Python

**Quando usar n8n**:
- Workflows complexos com multiplas etapas
- Equipe nao-tecnica precisa modificar logica
- Integracao com muitos servicos externos

### 29. Posso integrar com Google Sheets ao inves de Excel?

**Sim!** Usar API do Google Sheets.

**Instalacao**:
```bash
pip install gspread oauth2client
```

**Script modificado (processar_inativos_sheets.py)**:
```python
import gspread
from oauth2client.service_account import ServiceAccountCredentials

scope = ["https://spreadsheets.google.com/feeds", ...]
creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
client = gspread.authorize(creds)

# Abrir planilha
sheet = client.open("Alunos Inativos").sheet1
dados = sheet.get_all_records()

# Processar e inserir no Supabase
for aluno in dados:
    supabase.table("leads").insert({
        "nome": aluno["Nome"],
        "telefone": normalizar_telefone(aluno["Telefone"]),
        ...
    }).execute()
```

**Vantagem**: Sincronizacao em tempo real (sheet atualiza -> script detecta)

---

## Performance

### 30. Sistema esta lento. Como otimizar?

**Diagnostico**:

1. **Verificar indices no Supabase**:
```sql
-- Listar indices existentes
SELECT * FROM pg_indexes WHERE tablename = 'leads';

-- Criar indices faltantes
CREATE INDEX idx_leads_composite
ON leads(consentido, opt_out, whatsapp_ativado)
WHERE consentido = true AND opt_out = false;
```

2. **Otimizar query**:
```sql
-- Antes (lento)
SELECT * FROM leads
WHERE consentido = true
  AND opt_out = false
  AND whatsapp_ativado = false;

-- Depois (rapido com indice)
SELECT id, nome, telefone FROM leads_para_ativar;
-- Selecionar apenas campos necessarios
```

3. **Aumentar recursos Railway**:
- Settings > Resources > Memory: 512 MB -> 1 GB

4. **Adicionar cache em script Python**:
```python
import functools

@functools.lru_cache(maxsize=100)
def buscar_leads():
    return supabase.table("leads_para_ativar").select("*").execute()
```

5. **Paralelizar envios** (avancado):
```python
import concurrent.futures

def enviar_mensagem(lead):
    # ... logica de envio

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    executor.map(enviar_mensagem, leads)
```

**⚠️ Cuidado**: Paralelizacao pode violar rate limits do WhatsApp!

---

## Bonus: Perguntas Avancadas

### 31. Como implementar testes A/B de mensagens?

**Estrategia**:

1. **Criar campo "variante_mensagem"** na tabela leads
2. **Distribuir aleatoriamente**:
```sql
UPDATE leads
SET variante_mensagem = CASE
    WHEN RANDOM() < 0.5 THEN 'A'
    ELSE 'B'
END;
```

3. **Modificar script Python**:
```python
for lead in leads:
    if lead["variante_mensagem"] == "A":
        mensagem = MENSAGEM_VARIANTE_A
    else:
        mensagem = MENSAGEM_VARIANTE_B

    enviar(mensagem)
```

4. **Analisar resultados**:
```sql
SELECT
    variante_mensagem,
    COUNT(*) as total_enviados,
    COUNT(*) FILTER (WHERE resposta_recebida = true) as respostas,
    ROUND(COUNT(*) FILTER (WHERE resposta_recebida = true) * 100.0 / COUNT(*), 2) as taxa_resposta
FROM leads
JOIN whatsapp_envios ON leads.id = whatsapp_envios.lead_id
GROUP BY variante_mensagem;
```

### 32. Como criar dashboard de metricas?

**Opcoes**:

**Opcao 1: Metabase (open-source)**
- Conectar ao Supabase PostgreSQL
- Criar dashboards visuais
- Compartilhar com equipe

**Opcao 2: Supabase Dashboard Customizado**
```javascript
// Criar funcao SQL que retorna metricas
CREATE OR REPLACE FUNCTION metricas_resumo()
RETURNS JSON AS $$
SELECT json_build_object(
    'total_leads', (SELECT COUNT(*) FROM leads),
    'pendentes', (SELECT COUNT(*) FROM leads_para_ativar),
    'ativados', (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = true),
    'opt_outs', (SELECT COUNT(*) FROM leads WHERE opt_out = true),
    'taxa_sucesso_30d', (
        SELECT ROUND(COUNT(*) FILTER (WHERE status_envio = 'sucesso') * 100.0 / COUNT(*), 2)
        FROM whatsapp_envios
        WHERE enviado_em > NOW() - INTERVAL '30 days'
    )
);
$$ LANGUAGE sql;
```

**Opcao 3: Google Data Studio**
- Conectar via Supabase API
- Templates gratuitos disponiveis

### 33. Como criar sistema de prioridade (enviar primeiro para leads mais valiosos)?

**Adicionar campo "prioridade"**:
```sql
ALTER TABLE leads ADD COLUMN prioridade INTEGER DEFAULT 5;

-- Definir prioridades
UPDATE leads SET prioridade = 10 WHERE plano = 'anual'; -- Alta
UPDATE leads SET prioridade = 5 WHERE plano = 'mensal';  -- Media
UPDATE leads SET prioridade = 1 WHERE plano = 'avulso';  -- Baixa
```

**Modificar view**:
```sql
CREATE OR REPLACE VIEW leads_para_ativar AS
SELECT *
FROM leads
WHERE consentido = true
  AND opt_out = false
  AND whatsapp_ativado = false
ORDER BY prioridade DESC, created_at ASC  -- Prioridade alta primeiro
LIMIT 30;
```

---

**Ultima atualizacao**: 2025-10-05
**Versao**: 1.0
**Total de perguntas**: 33

**Nao encontrou sua duvida?**
- Abra uma issue no GitHub: [Link]
- Consulte a documentacao completa: `/docs`
- Entre no Discord da comunidade: [Link]
