# Roteiro para Tutorial em Video - FFGYM WhatsApp Reativacao

**Duracao**: 10 minutos
**Publico-alvo**: Usuarios tecnicos (donos de academia, gestores de TI)
**Objetivo**: Demonstrar setup completo do zero ate primeiro envio

---

## Estrutura do Video

1. **Introducao** (0:00 - 1:00) - 1 min
2. **Setup Supabase** (1:00 - 3:00) - 2 min
3. **Deploy WAHA no Railway** (3:00 - 5:00) - 2 min
4. **Configuracao Python** (5:00 - 7:00) - 2 min
5. **Primeiro Envio** (7:00 - 9:00) - 2 min
6. **Encerramento** (9:00 - 10:00) - 1 min

---

## [CENA 1] Introducao (0:00 - 1:00)

### Texto de Narracao

```
Ola! Neste tutorial, vou mostrar como configurar do zero um sistema
automatizado de reativacao de alunos inativos via WhatsApp.

Vamos usar tecnologias gratuitas e open-source:
- Supabase para banco de dados PostgreSQL
- WAHA para conectar ao WhatsApp
- Railway para hospedar o WAHA
- Python para automacao

Ao final deste video, voce tera um sistema funcionando que envia
ate 30 mensagens personalizadas por dia, totalmente em conformidade
com a LGPD.

Vamos comecar!
```

### Screenshots Sugeridos

**[TELA 1]**: Slide de titulo
```
┌─────────────────────────────────────┐
│  Sistema WhatsApp Reativacao FFGYM  │
│                                     │
│  Setup Completo em 10 Minutos       │
│                                     │
│  [Logo FFGYM]                       │
└─────────────────────────────────────┘
```

**[TELA 2]**: Diagrama de arquitetura simplificado
```
┌───────────┐     ┌──────────┐     ┌─────────┐
│  Excel    │────▶│ Supabase │────▶│  WAHA   │
│ Alunos    │     │PostgreSQL│     │ Railway │
└───────────┘     └──────────┘     └─────────┘
                                        │
                                        ▼
                                  ┌──────────┐
                                  │WhatsApp  │
                                  │ Aluno    │
                                  └──────────┘
```

**[TELA 3]**: Lista de requisitos
```
Requisitos:
✓ Conta Google (gratuita)
✓ Conta GitHub (gratuita)
✓ Numero WhatsApp Business
✓ Excel com lista de alunos
✓ Python 3.8+ instalado
```

---

## [CENA 2] Setup Supabase (1:00 - 3:00)

### Texto de Narracao

```
Primeiro, vamos configurar o banco de dados no Supabase.

[Abrindo navegador]
Acesse supabase.com e clique em "Start your project".
Faca login com sua conta Google.

[Criando projeto]
Clique em "New Project". Preencha:
- Nome: "ffgym-whatsapp"
- Database Password: anote essa senha!
- Region: South America (Sao Paulo)

Aguarde 2 minutos enquanto o Supabase provisiona seu banco.

[Projeto criado]
Perfeito! Agora vamos criar as tabelas.
Clique em "SQL Editor" no menu lateral.

[Colando schema]
Vou colar aqui o schema completo do banco de dados.
Este schema ja inclui:
- Tabela de leads com validacao LGPD
- Tabela de logs de envio
- Triggers para normalizacao automatica de telefones
- Funcao de opt-out

Execute o SQL. Pronto! Banco criado.

[Pegando credenciais]
Agora vamos pegar as credenciais. Clique em Settings > API.
Copie:
1. Project URL
2. service_role key (clique em "Reveal" para ver)

IMPORTANTE: Use service_role, nao anon key!

Guarde essas credenciais, vamos usar daqui a pouco.
```

### Screenshots Sugeridos

**[SCREENSHOT 1]**: Pagina inicial Supabase
- URL: `https://supabase.com`
- Destaque botao "Start your project"

**[SCREENSHOT 2]**: Formulario New Project
```
┌─────────────────────────────────────┐
│ New Project                         │
├─────────────────────────────────────┤
│ Name: [ffgym-whatsapp]              │
│ Database Password: [•••••••••]      │
│ Region: [South America (Sao Paulo)] │
│                                     │
│ [Create new project]                │
└─────────────────────────────────────┘
```

**[SCREENSHOT 3]**: SQL Editor com schema
- Mostrar arquivo `supabase/schema.sql` aberto
- Destaque botao "Run" (F5)

**[SCREENSHOT 4]**: Pagina Settings > API
```
┌─────────────────────────────────────┐
│ Project API keys                    │
├─────────────────────────────────────┤
│ URL                                 │
│ https://xxx.supabase.co             │
│                                     │
│ anon public                         │
│ eyJhbGciOi... [NAO USAR ESTA]       │
│                                     │
│ service_role secret ◄─── USAR ESTA │
│ eyJhbGciOi... [Reveal]              │
└─────────────────────────────────────┘
```

**[SCREENSHOT 5]**: Tabelas criadas
- Table Editor mostrando `leads` e `whatsapp_envios`

---

## [CENA 3] Deploy WAHA no Railway (3:00 - 5:00)

### Texto de Narracao

```
Agora vamos hospedar o WAHA, que e a ponte entre nossa aplicacao
e o WhatsApp.

[Abrindo Railway]
Acesse railway.app e faca login com GitHub.

[Criando projeto]
Clique em "New Project" > "Deploy from Docker Image".

Cole a imagem: devlikeapro/waha:latest

[Configurando]
Railway vai criar o container automaticamente.
Isso leva uns 2 minutos.

[Gerando dominio publico]
Quando finalizar, clique em Settings > Networking.
Clique em "Generate Domain".

Copie essa URL, ela sera nosso WAHA_BASE_URL.

[Verificando logs]
Agora vem a parte importante: conectar o WhatsApp.
Clique em "View Logs".

Nos primeiros 30 segundos, vai aparecer um QR Code em ASCII art.

[Escaneando QR Code]
Abra seu WhatsApp Business no celular.
Va em Configuracoes > Dispositivos Conectados.
Clique em "Conectar Dispositivo".
Escaneie o QR Code que apareceu nos logs.

[Conexao confirmada]
Perfeito! Nos logs vai aparecer "Session default: WORKING".

[Testando]
Vamos testar se esta funcionando. Abra o terminal.
```

```bash
curl https://seu-app.up.railway.app/health
```

```
Deve retornar: {"status": "ok"}

Pronto! WAHA configurado e conectado.
```

### Screenshots Sugeridos

**[SCREENSHOT 1]**: Railway Dashboard
- URL: `https://railway.app/new`
- Destaque "Deploy from Docker Image"

**[SCREENSHOT 2]**: Campo de Docker Image
```
┌─────────────────────────────────────┐
│ Docker Image                        │
├─────────────────────────────────────┤
│ devlikeapro/waha:latest             │
│                                     │
│ [Deploy]                            │
└─────────────────────────────────────┘
```

**[SCREENSHOT 3]**: Railway Deployment em progresso
```
Building...  ████████████░░░░ 75%
```

**[SCREENSHOT 4]**: Settings > Networking
```
┌─────────────────────────────────────┐
│ Public Networking                   │
├─────────────────────────────────────┤
│ Generate Domain                     │
│                                     │
│ https://waha-prod.up.railway.app    │
│ [Copy]                              │
└─────────────────────────────────────┘
```

**[SCREENSHOT 5]**: Logs com QR Code
```
┌─────────────────────────────────────┐
│ Container Logs                      │
├─────────────────────────────────────┤
│ [WAHA] Starting session: default    │
│                                     │
│ █████████████████████████████       │
│ ██ ▄▄▄▄▄ █▀█ █▄▀▄ ▄█ ▄▄▄▄▄ ██      │
│ ██ █   █ █▀▀▀█ ▀█▄ █ █   █ ██      │
│ ██ █▄▄▄█ █▀ █▀▀ ▀▀▄█ █▄▄▄█ ██      │
│ ██▄▄▄▄▄▄▄█▄▀ ▀▄█ █ █▄▄▄▄▄▄▄██      │
│ [... QR Code ASCII ...]             │
│                                     │
│ [WAHA] Session default: WORKING     │
└─────────────────────────────────────┘
```

**[SCREENSHOT 6]**: WhatsApp celular escaneando
- Tela do celular mostrando "Dispositivos Conectados"
- Camera apontando para QR Code

**[SCREENSHOT 7]**: Teste curl no terminal
```
PS C:\> curl https://waha-prod.up.railway.app/health
{"status":"ok","version":"2024.10.1"}
```

---

## [CENA 4] Configuracao Python (5:00 - 7:00)

### Texto de Narracao

```
Agora vamos configurar os scripts Python que fazem a magica acontecer.

[Clonando repositorio]
Primeiro, clone o repositorio do GitHub:
```

```bash
git clone https://github.com/seu-usuario/ffgym-whatsapp.git
cd ffgym-whatsapp
```

```
[Instalando dependencias]
Instale as dependencias Python:
```

```bash
cd scripts
pip install -r requirements.txt
```

```
Isso instala: supabase-py, requests, pandas, openpyxl.

[Configurando .env]
Agora vamos criar o arquivo de configuracao.
Copie o template:
```

```bash
cd ..\ops
copy .env.sample .env
notepad .env
```

```
Preencha com as credenciais que copiamos:

SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_SERVICE_ROLE=eyJhbGc...
WAHA_BASE_URL=https://seu-app.up.railway.app
WAHA_SESSION=default
LIMITE_DIARIO=30

Salve e feche.

[Preparando dados]
Agora vamos processar a planilha de alunos inativos.
Coloque seu arquivo Excel em Downloads.

Execute:
```

```bash
cd ..\scripts
python processar_inativos.py
```

```
O script vai:
1. Ler o Excel
2. Normalizar telefones para formato +5565XXXX
3. Gerar um arquivo SQL com os INSERTs

[Inserindo no banco]
Abra o arquivo gerado: inserir_inativos.sql
Copie todo o conteudo.

Volte ao Supabase > SQL Editor.
Cole o SQL e execute.

Pronto! Seus leads estao no banco.

Vamos verificar:
```

```sql
SELECT COUNT(*) FROM leads_para_ativar;
```

```
Deve mostrar o numero de alunos prontos para receber mensagem.
```

### Screenshots Sugeridos

**[SCREENSHOT 1]**: Terminal clonando repo
```bash
PS C:\Users\Lion> git clone https://github.com/...
Cloning into 'ffgym-whatsapp'...
remote: Enumerating objects: 150, done.
Receiving objects: 100% (150/150), done.
```

**[SCREENSHOT 2]**: Instalacao de dependencias
```bash
PS C:\...\scripts> pip install -r requirements.txt
Collecting supabase==2.3.0
Collecting requests==2.31.0
...
Successfully installed supabase-2.3.0 requests-2.31.0
```

**[SCREENSHOT 3]**: Arquivo .env aberto no Notepad
```
SUPABASE_URL=https://eiqzckhcmmfyddruaxdj.supabase.co
SUPABASE_SERVICE_ROLE=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
WAHA_BASE_URL=https://waha-prod.up.railway.app
WAHA_SEND_TEXT_PATH=/api/sendText
WAHA_SESSION=default
LIMITE_DIARIO=30
```

**[SCREENSHOT 4]**: Arquivo Excel de exemplo
```
┌────────────────────┬──────────────┬───────────┐
│ Nome               │ Telefone     │ Email     │
├────────────────────┼──────────────┼───────────┤
│ Joao Silva         │ 65999998888  │ joao@...  │
│ Maria Santos       │ 65988887777  │ maria@... │
│ Pedro Oliveira     │ 65977776666  │ pedro@... │
└────────────────────┴──────────────┴───────────┘
```

**[SCREENSHOT 5]**: Executando processar_inativos.py
```bash
PS C:\...\scripts> python processar_inativos.py
Processando planilha: C:\Users\...\AlunosInativos.xlsx
Encontrados 45 registros
Normalizando telefones...
  - 65999998888 -> +5565999998888 ✓
  - 65988887777 -> +5565988887777 ✓
  ...
Gerando SQL: inserir_inativos.sql
Concluido! 45 leads prontos para inserir.
```

**[SCREENSHOT 6]**: Arquivo inserir_inativos.sql gerado
```sql
INSERT INTO public.leads (nome, telefone, email, consentido, ...)
VALUES
('Joao Silva', '+5565999998888', 'joao@...', true, ...),
('Maria Santos', '+5565988887777', 'maria@...', true, ...),
...
```

**[SCREENSHOT 7]**: Supabase SQL Editor executando INSERT
- Mostrar SQL colado
- Destaque botao "Run" (F5)
- Resultado: "45 rows affected"

**[SCREENSHOT 8]**: Verificacao no Supabase
```sql
SELECT COUNT(*) FROM leads_para_ativar;

┌───────┐
│ count │
├───────┤
│    45 │
└───────┘
```

---

## [CENA 5] Primeiro Envio (7:00 - 9:00)

### Texto de Narracao

```
Momento da verdade: vamos enviar as primeiras mensagens!

[Teste manual]
Primeiro, vamos fazer um teste manual.
Execute:
```

```bash
python enviar_diario.py
```

```
O script vai:
1. Conectar ao Supabase
2. Buscar ate 30 leads pendentes
3. Para cada lead:
   - Formatar mensagem personalizada
   - Enviar via WAHA
   - Registrar resultado

[Acompanhando execucao]
Veja o output:

"Carregando variaveis de ambiente..."
"Conectando ao Supabase..."
"Encontrados 30 leads para processar"

"[1/30] Enviando para Joao Silva (+5565999998888)..."
"  ✓ Mensagem enviada com sucesso!"

"[2/30] Enviando para Maria Santos (+5565988887777)..."
"  ✓ Mensagem enviada com sucesso!"

E assim por diante.

[Verificando no WhatsApp]
Agora pegue seu celular e veja as mensagens sendo entregues!

[Verificando logs no banco]
Vamos ver os logs no Supabase:
```

```sql
SELECT
    l.nome,
    e.status_envio,
    e.enviado_em
FROM whatsapp_envios e
JOIN leads l ON e.lead_id = l.id
ORDER BY e.enviado_em DESC
LIMIT 10;
```

```
Perfeito! Todas marcadas como "sucesso".

[Configurando automacao diaria]
Agora vamos agendar para rodar automaticamente todo dia as 9h.

Windows: Vamos usar o Task Scheduler.
Execute como Administrador:
```

```bash
cd scripts
criar_tarefa_agendada.bat
```

```
Isso cria uma tarefa agendada que roda o script todo dia as 9h.

[Verificando Task Scheduler]
Abra o Task Scheduler: Win + R > taskschd.msc
Procure por "EnviarWhatsAppDiario"

Clique direito > Properties:
- Trigger: Daily, 9:00 AM
- Action: python.exe enviar_diario.py
- Run whether user is logged on or not

Pronto! Sistema configurado e rodando automaticamente!

[Teste de opt-out]
Agora vou mostrar como um aluno pode cancelar.

Respondo "PARAR" em uma das mensagens.

O sistema processa e marca como opt-out.
Vamos verificar:
```

```sql
SELECT nome, opt_out, data_opt_out
FROM leads
WHERE telefone = '+5565999998888';
```

```
Perfeito! Opt-out registrado.
Esse lead nao vai mais receber mensagens.

Em 30 dias, ele sera automaticamente excluido do banco,
em conformidade com a LGPD.
```

### Screenshots Sugeridos

**[SCREENSHOT 1]**: Terminal executando enviar_diario.py
```bash
PS C:\...\scripts> python enviar_diario.py

=== FFGYM - Envio Diario WhatsApp ===
Carregando variaveis de ambiente...
Conectando ao Supabase...
Buscando leads para ativar (limite: 30)...
Encontrados 30 leads para processar

[1/30] Enviando para Joao Silva (+5565999998888)...
Mensagem: "Ola Joao Silva! Sentimos sua falta na FFGYM..."
  ✓ Enviado com sucesso! (ID: ABGGFlA5FpafAgo)

[2/30] Enviando para Maria Santos (+5565988887777)...
Mensagem: "Ola Maria Santos! Sentimos sua falta na FFGYM..."
  ✓ Enviado com sucesso! (ID: ABGGFlA5FpafAhp)

...

[30/30] Enviando para Carlos Lima (+5565955554444)...
  ✓ Enviado com sucesso!

=== Resumo ===
Total enviados: 30
Sucessos: 30
Falhas: 0
Taxa de sucesso: 100.0%

Execucao finalizada em 1m 23s
```

**[SCREENSHOT 2]**: WhatsApp no celular recebendo mensagens
```
┌────────────────────────────────────┐
│ FFGYM                              │
├────────────────────────────────────┤
│ Ola Joao Silva! 👋                 │
│                                    │
│ Sentimos sua falta na FFGYM!       │
│ Estamos com uma promocao especial  │
│ de reativacao so para voce.        │
│                                    │
│ Para cancelar, responda PARAR.     │
│ Autorizado em 2025-10-01.          │
│                                    │
│                           09:12 ✓✓ │
└────────────────────────────────────┘
```

**[SCREENSHOT 3]**: Supabase Table Editor - whatsapp_envios
```
┌──────────┬────────────────┬────────────┬──────────────────────┐
│ lead_id  │ nome           │ status     │ enviado_em           │
├──────────┼────────────────┼────────────┼──────────────────────┤
│ uuid-001 │ Joao Silva     │ sucesso    │ 2025-10-05 09:12:01  │
│ uuid-002 │ Maria Santos   │ sucesso    │ 2025-10-05 09:12:04  │
│ uuid-003 │ Pedro Oliveira │ sucesso    │ 2025-10-05 09:12:07  │
│ ...      │ ...            │ ...        │ ...                  │
└──────────┴────────────────┴────────────┴──────────────────────┘
```

**[SCREENSHOT 4]**: Windows Task Scheduler
```
┌────────────────────────────────────────────────────────┐
│ Task Scheduler Library                                 │
├────────────────────────────────────────────────────────┤
│ Name                    Triggers        Last Run       │
│ EnviarWhatsAppDiario    Daily 9:00 AM   10/05 9:00 AM │
│                                         Success (0x0)  │
│                                                        │
│ [Properties] [Run] [Disable]                          │
└────────────────────────────────────────────────────────┘
```

**[SCREENSHOT 5]**: Task Properties - Triggers
```
┌─────────────────────────────────────┐
│ Edit Trigger                        │
├─────────────────────────────────────┤
│ Begin the task:  [On a schedule ▼] │
│ Settings:        [●] Daily          │
│ Start:           [10/05/2025 9:00]  │
│ Recur every:     [1] days           │
│                                     │
│ [✓] Enabled                         │
│                                     │
│ [OK] [Cancel]                       │
└─────────────────────────────────────┘
```

**[SCREENSHOT 6]**: WhatsApp - Aluno respondendo PARAR
```
┌────────────────────────────────────┐
│ Joao Silva                         │
├────────────────────────────────────┤
│ FFGYM                              │
│ Ola Joao Silva! Sentimos sua...    │
│                           09:12 ✓✓ │
│                                    │
│ Joao Silva                         │
│ PARAR                              │
│                           09:25 ✓  │
│                                    │
│ FFGYM                              │
│ Voce foi removido da lista.        │
│ Seus dados serao excluidos em      │
│ 30 dias. Obrigado!                 │
│                           09:25 ✓✓ │
└────────────────────────────────────┘
```

**[SCREENSHOT 7]**: Supabase - Lead com opt-out
```sql
SELECT nome, opt_out, data_opt_out, data_exclusao_programada
FROM leads WHERE telefone = '+5565999998888';

┌──────────────┬─────────┬──────────────────────┬───────────────────────┐
│ nome         │ opt_out │ data_opt_out         │ data_exclusao_prog... │
├──────────────┼─────────┼──────────────────────┼───────────────────────┤
│ Joao Silva   │ true    │ 2025-10-05 09:25:33  │ 2025-11-04 09:25:33   │
└──────────────┴─────────┴──────────────────────┴───────────────────────┘
```

---

## [CENA 6] Encerramento (9:00 - 10:00)

### Texto de Narracao

```
Parabens! Voce configurou um sistema completo de reativacao via WhatsApp!

[Recap rapido]
Em 10 minutos, fizemos:
✓ Banco de dados PostgreSQL no Supabase
✓ WAHA conectado ao WhatsApp no Railway
✓ Scripts Python para processamento e envio
✓ Automacao diaria via Task Scheduler
✓ Conformidade LGPD com opt-out

[Proximos passos]
Agora voce pode:
1. Customizar a mensagem em enviar_diario.py
2. Ajustar o limite diario (default 30)
3. Adicionar mais leads via Excel
4. Monitorar logs no Supabase
5. Implementar webhook para opt-out automatico

[Recursos adicionais]
No repositorio voce encontra:
- Documentacao completa em /docs
- Guia de troubleshooting
- FAQ com 20+ perguntas
- Scripts de manutencao

[Suporte]
Se tiver duvidas:
- Abra uma issue no GitHub
- Consulte a documentacao
- Entre no Discord da comunidade

[Chamada para acao]
Se este tutorial foi util, deixe uma estrela no GitHub!

Link na descricao.

Obrigado por assistir e bons envios!
```

### Screenshots Sugeridos

**[SCREENSHOT 1]**: Slide de resumo
```
┌─────────────────────────────────────┐
│ Parabens! Sistema Configurado! ✓    │
│                                     │
│ ✓ Supabase PostgreSQL               │
│ ✓ WAHA + Railway                    │
│ ✓ Scripts Python                    │
│ ✓ Automacao Diaria                  │
│ ✓ LGPD Compliance                   │
│                                     │
│ Pronto para enviar mensagens!       │
└─────────────────────────────────────┘
```

**[SCREENSHOT 2]**: Dashboard completo (mockup)
```
┌─────────────────────────────────────────────────────┐
│ FFGYM WhatsApp Dashboard                            │
├─────────────────────────────────────────────────────┤
│ Total Leads: 450        Ativados: 120               │
│ Pendentes: 330          Opt-out: 12                 │
│                                                     │
│ Taxa de Sucesso (30 dias): 94.8%                   │
│                                                     │
│ Proxima Execucao: Amanha, 09:00                    │
│                                                     │
│ Ultimos Envios:                                    │
│ • 10/05 09:12 - 30 enviados - 30 sucessos          │
│ • 10/04 09:12 - 30 enviados - 29 sucessos          │
│ • 10/03 09:12 - 30 enviados - 30 sucessos          │
└─────────────────────────────────────────────────────┘
```

**[SCREENSHOT 3]**: Estrutura de pastas do projeto
```
C:\FFGYM-WHATSAPP\
├── docs/
│   ├── ARQUITETURA.md
│   ├── FAQ.md
│   ├── GUIA_TROUBLESHOOTING.md
│   └── MANUTENCAO.md
├── scripts/
│   ├── processar_inativos.py
│   ├── enviar_diario.py
│   ├── requirements.txt
│   └── executar_envio.bat
├── supabase/
│   └── schema.sql
├── ops/
│   ├── .env.sample
│   └── .env
└── README.md
```

**[SCREENSHOT 4]**: GitHub repository
```
┌─────────────────────────────────────────────────────┐
│ seu-usuario/ffgym-whatsapp                    ★ 42  │
├─────────────────────────────────────────────────────┤
│ Sistema de reativacao WhatsApp para academias      │
│                                                     │
│ [Code] [Issues] [Pull requests] [Wiki]            │
│                                                     │
│ README.md                                          │
│ Quick Start: 5 minutos para primeiro envio        │
│                                                     │
│ ⭐ Star this repo if it helped you!                │
└─────────────────────────────────────────────────────┘
```

**[SCREENSHOT 5]**: Chamada final
```
┌─────────────────────────────────────┐
│                                     │
│  Obrigado por assistir!             │
│                                     │
│  📚 Documentacao completa:          │
│  github.com/...                     │
│                                     │
│  💬 Duvidas? Abra uma issue!        │
│                                     │
│  ⭐ Deixe uma estrela no GitHub!    │
│                                     │
│  [Logo FFGYM]                       │
│                                     │
└─────────────────────────────────────┘
```

---

## Notas de Producao

### Equipamento Recomendado
- Microfone: Blue Yeti ou similar (audio claro)
- Software de gravacao: OBS Studio (gratuito)
- Editor: DaVinci Resolve ou Camtasia
- Resolucao: 1920x1080 (Full HD)
- Frame rate: 30 fps

### Configuracoes OBS
- Canvas: 1920x1080
- Bitrate: 5000 kbps
- Encoder: x264
- Audio: 192 kbps AAC

### Cenas OBS

**Cena 1: "Intro"**
- Webcam (canto superior direito, 320x240)
- Slide de titulo (fullscreen)
- Audio: Musica de fundo suave (volume 30%)

**Cena 2: "Desktop"**
- Screen capture (fullscreen)
- Webcam (canto inferior direito, pequena)
- Destaque de mouse (circular)

**Cena 3: "Terminal"**
- Screen capture focado (crop no terminal)
- Font size aumentado (16pt)
- Syntax highlighting ativo

**Cena 4: "Navegador"**
- Screen capture focado (crop na janela do navegador)
- Zoom em elementos importantes (animations)

**Cena 5: "Outro"**
- Webcam (fullscreen ou 80%)
- Slide de encerramento
- Creditos

### Edicao Pos-Producao

**Cortes a fazer**:
- Remover pausas longas (>3s)
- Acelerar instalacoes (2x speed com overlay "Aguarde...")
- Timelapse de deploy Railway (mostrar de 2min em 10s)

**Efeitos a adicionar**:
- Zoom em botoes importantes (ex: "Generate Domain")
- Setas apontando para campos (ex: credenciais Supabase)
- Caixas de destaque em texto (ex: "service_role key")
- Lower thirds com titulos de secao
- Transitions suaves entre cenas (fade, 0.5s)

**Audio**:
- Normalizar audio (-14 LUFS)
- Remover ruido de fundo (Noise Gate)
- Adicionar musica de fundo nas secoes de instalacao (volume 20%)
- Fade in/out em musicas

**Legendas**:
- Legendas em portugues (auto-generated + revisao manual)
- Legendas em ingles (opcional)
- Font: Arial, 24pt, fundo semi-transparente

### Checklist Pre-Gravacao

- [ ] Limpar desktop (remover icones desnecessarios)
- [ ] Fechar todas as abas do navegador (exceto necessarias)
- [ ] Limpar historico de terminal
- [ ] Preparar arquivos de exemplo (Excel, etc)
- [ ] Testar microfone (nivel de audio -12dB)
- [ ] Desabilitar notificacoes do Windows
- [ ] Aumentar font size do terminal (16pt)
- [ ] Aumentar zoom do navegador (125%)
- [ ] Ensaiar roteiro completo (pelo menos 1x)
- [ ] Preparar agua para hidratacao

### Checklist Pos-Gravacao

- [ ] Backup da gravacao bruta (2 copias)
- [ ] Edicao completa
- [ ] Revisar audio (sem ruidos, volume uniforme)
- [ ] Adicionar legendas
- [ ] Renderizar em 1080p (H.264, 5000kbps)
- [ ] Upload no YouTube/Vimeo
- [ ] Criar thumbnail atraente
- [ ] Escrever descricao com links
- [ ] Adicionar tags relevantes
- [ ] Compartilhar nas redes sociais

---

## Descricao do Video (YouTube)

```
Sistema completo de reativacao de alunos inativos via WhatsApp usando Supabase, WAHA e Python.

🎯 O que voce vai aprender:
✅ Configurar banco de dados PostgreSQL no Supabase
✅ Fazer deploy do WAHA no Railway
✅ Conectar WhatsApp Business
✅ Automatizar envios diarios com Python
✅ Garantir conformidade LGPD

⏱️ Timeline:
0:00 - Introducao
1:00 - Setup Supabase
3:00 - Deploy WAHA no Railway
5:00 - Configuracao Python
7:00 - Primeiro envio
9:00 - Encerramento

📚 Recursos:
🔗 Repositorio GitHub: https://github.com/...
📖 Documentacao completa: https://github.com/.../docs
💬 Discord da comunidade: https://discord.gg/...

🛠️ Tecnologias:
- Supabase (PostgreSQL)
- WAHA (WhatsApp HTTP API)
- Railway (Hosting)
- Python 3.10+

🆓 Tudo gratuito e open-source!

⭐ Se este video te ajudou, deixe um like e se inscreva no canal!

#WhatsApp #Automacao #Python #Supabase #LGPD #Marketing
```

---

## Tags do Video

```
whatsapp automation, python automation, supabase tutorial, waha api,
railway deploy, marketing automation, lgpd compliance, gym management,
customer reactivation, postgresql, whatsapp business api, n8n alternative,
academy software, fitness marketing, automated messaging, crm automation,
python tutorial, database setup, docker deployment, task scheduler
```

---

**Ultima atualizacao**: 2025-10-05
**Versao**: 1.0
**Estimativa de producao**: 3-4 horas (gravacao + edicao)
