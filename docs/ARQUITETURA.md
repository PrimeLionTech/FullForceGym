# Arquitetura do Sistema - FFGYM WhatsApp Reativacao

Este documento apresenta a arquitetura completa do sistema de reativacao de alunos inativos via WhatsApp.

## Indice

1. [Diagrama de Fluxo Completo](#diagrama-de-fluxo-completo)
2. [Diagrama de Banco de Dados (ERD)](#diagrama-de-banco-de-dados-erd)
3. [Diagrama de Sequencia de Envio](#diagrama-de-sequencia-de-envio)
4. [Diagrama de Componentes](#diagrama-de-componentes)
5. [Arquitetura de Seguranca LGPD](#arquitetura-de-seguranca-lgpd)
6. [Fluxo de Dados Detalhado](#fluxo-de-dados-detalhado)

---

## Diagrama de Fluxo Completo

```mermaid
graph TB
    Start([Usuario: Planilha Excel]) --> Process[processar_inativos.py]

    Process -->|Normaliza telefones| Validate{Validacao<br/>de dados}
    Validate -->|Dados invalidos| Error1[Log de erros]
    Validate -->|Dados validos| SQL[Gera inserir_inativos.sql]

    SQL --> Manual[Usuario executa SQL<br/>no Supabase Dashboard]
    Manual --> DB[(Supabase PostgreSQL)]

    DB --> Trigger1[normalize_telefone_trigger]
    Trigger1 --> Store[Armazena em tabela leads]

    Store --> Schedule[Agendador Diario<br/>Windows Task Scheduler]
    Schedule -->|09:00 diariamente| SendScript[enviar_diario.py]

    SendScript --> Query[SELECT leads_para_ativar<br/>LIMIT LIMITE_DIARIO]
    Query --> View[(View: leads_para_ativar)]
    View -->|Filtros LGPD| Filter{consentido=true<br/>opt_out=false<br/>whatsapp_ativado=false}

    Filter -->|Nenhum lead| NoLeads[Log: Sem leads pendentes]
    Filter -->|Leads encontrados| Loop[Itera sobre leads]

    Loop --> Format[Formata mensagem personalizada<br/>com nome e data_consentimento]
    Format --> Convert[Converte telefone para<br/>formato WAHA: XXXX@c.us]
    Convert --> APICall[POST /api/sendText<br/>WAHA Railway API]

    APICall --> WAHA{WAHA Status}
    WAHA -->|200 OK| Success[Marca whatsapp_ativado=true]
    WAHA -->|Erro| Failure[Mantem whatsapp_ativado=false]

    Success --> LogSuccess[INSERT whatsapp_envios<br/>status=sucesso]
    Failure --> LogFailure[INSERT whatsapp_envios<br/>status=falha]

    LogSuccess --> WhatsApp[Mensagem enviada<br/>via WhatsApp Business]
    LogFailure --> Retry[Lead permanece elegivel<br/>para proxima execucao]

    WhatsApp --> Student([Aluno recebe mensagem])
    Student -->|Responde PARAR| OptOut[Webhook processa opt-out]
    OptOut --> OptOutFunc[opt_out_lead function]
    OptOutFunc --> MarkOptOut[opt_out=true<br/>data_exclusao_programada=NOW+30d]

    style Start fill:#e1f5ff
    style DB fill:#ffe1e1
    style WAHA fill:#fff4e1
    style WhatsApp fill:#e1ffe1
    style Student fill:#f0e1ff
```

---

## Diagrama de Banco de Dados (ERD)

```mermaid
erDiagram
    LEADS ||--o{ WHATSAPP_ENVIOS : "has many"

    LEADS {
        uuid id PK "Primary Key"
        text nome "Nome completo do lead"
        text telefone "Formato +5565XXXXXXXXX UNIQUE"
        text email "Email opcional"
        boolean consentido "Default true"
        timestamp data_consentimento "Default NOW"
        text origem_consentimento "Ex: planilha_inativos"
        boolean whatsapp_ativado "Default false"
        boolean opt_out "Default false"
        timestamp data_opt_out "NULL ate opt-out"
        timestamp data_exclusao_programada "NOW+30d apos opt-out"
        timestamp created_at "Auto-generated"
        timestamp updated_at "Auto-updated via trigger"
    }

    WHATSAPP_ENVIOS {
        uuid id PK "Primary Key"
        uuid lead_id FK "References leads.id ON DELETE CASCADE"
        text mensagem_enviada "Conteudo completo da mensagem"
        text status_envio "sucesso ou falha"
        text resposta_api "JSON response da WAHA API"
        timestamp enviado_em "Default NOW"
    }

    LEADS_PARA_ATIVAR {
        uuid id "View - nao e tabela fisica"
        text nome "..."
        text telefone "..."
        text email "..."
        timestamp data_consentimento "..."
    }
```

### Restricoes e Indices

```sql
-- Indices para performance
CREATE INDEX idx_leads_whatsapp_ativado ON leads(whatsapp_ativado);
CREATE INDEX idx_leads_opt_out ON leads(opt_out);
CREATE INDEX idx_leads_consentido ON leads(consentido);
CREATE INDEX idx_whatsapp_envios_enviado_em ON whatsapp_envios(enviado_em);
CREATE INDEX idx_whatsapp_envios_lead_id ON whatsapp_envios(lead_id);

-- Constraint de telefone unico
ALTER TABLE leads ADD CONSTRAINT unique_telefone UNIQUE(telefone);

-- Foreign Key com cascade
ALTER TABLE whatsapp_envios
  ADD CONSTRAINT fk_lead
  FOREIGN KEY (lead_id)
  REFERENCES leads(id)
  ON DELETE CASCADE;
```

---

## Diagrama de Sequencia de Envio

```mermaid
sequenceDiagram
    participant Scheduler as Windows Task Scheduler
    participant Script as enviar_diario.py
    participant Supabase as Supabase PostgreSQL
    participant WAHA as WAHA API (Railway)
    participant WhatsApp as WhatsApp Business
    participant Student as Aluno

    Note over Scheduler: 09:00 diariamente
    Scheduler->>Script: Executa script Python

    Script->>Script: Carrega .env (SUPABASE_URL, WAHA_BASE_URL)
    Script->>Script: Valida variaveis de ambiente

    Script->>Supabase: SELECT * FROM leads_para_ativar LIMIT 30
    Supabase-->>Script: Retorna leads (filtrados por consentido, opt_out, whatsapp_ativado)

    alt Nenhum lead encontrado
        Script->>Script: Log: "Nenhum lead pendente"
        Script-->>Scheduler: Finaliza execucao (exit 0)
    end

    loop Para cada lead (max 30)
        Script->>Script: Formata mensagem com {nome}, {data_consentimento}
        Script->>Script: Converte telefone: +5565XXXX -> 5565XXXX@c.us

        Script->>WAHA: POST /api/sendText<br/>{chatId, text, session}

        alt WAHA retorna 200 OK
            WAHA->>WhatsApp: Envia mensagem via API oficial
            WhatsApp-->>Student: Mensagem entregue
            WAHA-->>Script: {status: "success", messageId: "..."}

            Script->>Supabase: UPDATE leads SET whatsapp_ativado=true WHERE id=X
            Script->>Supabase: INSERT whatsapp_envios (status=sucesso)
            Supabase-->>Script: Confirmacao

        else WAHA retorna erro (4xx/5xx)
            WAHA-->>Script: {error: "Session not found"} ou timeout

            Script->>Supabase: INSERT whatsapp_envios (status=falha)
            Note over Script: Lead permanece whatsapp_ativado=false
            Script->>Script: Log erro detalhado
        end

        Script->>Script: Sleep 2s (rate limiting)
    end

    Script->>Script: Log final: "X mensagens enviadas, Y falhas"
    Script-->>Scheduler: Finaliza execucao

    Note over Student: Aluno pode responder PARAR
    Student->>WhatsApp: Responde "PARAR"
    WhatsApp->>WAHA: Webhook recebe mensagem
    WAHA->>Script: Webhook endpoint (futuro)
    Script->>Supabase: SELECT opt_out_lead('+5565XXXX')
    Supabase->>Supabase: UPDATE opt_out=true, data_exclusao_programada=NOW+30d
    Supabase-->>WAHA: Confirmacao
    WAHA->>WhatsApp: Envia confirmacao ao aluno
    WhatsApp-->>Student: "Voce foi removido da lista"
```

---

## Diagrama de Componentes

```mermaid
graph TB
    subgraph "Camada de Entrada"
        Excel[Excel: AlunosInativos.xlsx]
        WebForm[Formulario Web futuro]
    end

    subgraph "Camada de Processamento Python"
        ProcessScript[processar_inativos.py]
        SendScript[enviar_diario.py]
        OptOutScript[webhook_optout.py futuro]
    end

    subgraph "Camada de Persistencia Supabase"
        DB[(PostgreSQL Database)]
        LeadsTable[Tabela: leads]
        EnviosTable[Tabela: whatsapp_envios]
        LeadsView[View: leads_para_ativar]
        Triggers[Triggers: normalize_telefone, update_at]
        Functions[Functions: opt_out_lead]
    end

    subgraph "Camada de Integracao WAHA Railway"
        WAHA[WAHA Container Docker]
        WAHASession[Session Manager]
        WAHAAPI[API REST /api/sendText]
    end

    subgraph "Camada de Comunicacao Externa"
        WhatsAppAPI[WhatsApp Business API]
        WhatsAppUser[Usuario Final WhatsApp]
    end

    subgraph "Camada de Automacao"
        TaskScheduler[Windows Task Scheduler]
        n8nWorkflow[n8n Workflow opcional]
    end

    subgraph "Camada de Configuracao"
        EnvFile[.env file]
        EnvVars[Environment Variables]
    end

    Excel --> ProcessScript
    WebForm -.->|Futuro| ProcessScript
    ProcessScript -->|Gera SQL| DB

    TaskScheduler -->|09:00 diariamente| SendScript
    n8nWorkflow -.->|Alternativa| SendScript

    SendScript --> DB
    DB --> LeadsView
    LeadsView --> SendScript

    SendScript -->|POST request| WAHAAPI
    WAHAAPI --> WAHASession
    WAHASession --> WhatsAppAPI
    WhatsAppAPI --> WhatsAppUser

    WhatsAppUser -->|Responde PARAR| WhatsAppAPI
    WhatsAppAPI -.->|Webhook futuro| OptOutScript
    OptOutScript -.-> Functions

    SendScript --> EnvVars
    ProcessScript --> EnvVars
    EnvFile --> EnvVars

    DB --> LeadsTable
    DB --> EnviosTable
    DB --> Triggers
    DB --> Functions

    SendScript -->|Log envios| EnviosTable
    Triggers -->|Auto-normaliza| LeadsTable
    Functions -->|Marca opt-out| LeadsTable

    style Excel fill:#e1f5ff
    style DB fill:#ffe1e1
    style WAHA fill:#fff4e1
    style WhatsAppAPI fill:#e1ffe1
    style TaskScheduler fill:#f0e1ff
```

### Descricao dos Componentes

| Componente | Tecnologia | Responsabilidade | Localizacao |
|-----------|-----------|-----------------|-------------|
| **processar_inativos.py** | Python 3.x + pandas | Processa Excel, normaliza telefones, gera SQL | `scripts/` |
| **enviar_diario.py** | Python 3.x + supabase-py | Envia mensagens WhatsApp via WAHA | `scripts/` |
| **Supabase PostgreSQL** | PostgreSQL 15 (serverless) | Armazena leads, logs, triggers LGPD | Cloud Supabase |
| **WAHA** | Docker + Node.js | Ponte entre API HTTP e WhatsApp Web | Railway |
| **Windows Task Scheduler** | Windows nativo | Executa enviar_diario.py diariamente 09:00 | Sistema operacional |
| **n8n (opcional)** | Docker + Node.js | Alternativa para automacao visual | `infra/docker-compose.yml` |

---

## Arquitetura de Seguranca LGPD

```mermaid
graph TB
    subgraph "Controles de Entrada"
        Consent[Checkbox de Consentimento]
        ConsentDate[Registro data_consentimento]
        ConsentOrigin[Registro origem_consentimento]
    end

    subgraph "Camada de Validacao"
        CheckConsent{consentido=true?}
        CheckOptOut{opt_out=false?}
        CheckActivated{whatsapp_ativado=false?}
    end

    subgraph "Camada de Processamento"
        LeadsView[View: leads_para_ativar<br/>Aplica filtros LGPD]
        SendProcess[Processo de envio]
    end

    subgraph "Camada de Auditoria"
        AuditLog[whatsapp_envios<br/>Registra toda acao]
        Timestamp[Timestamp enviado_em]
        StatusLog[Status: sucesso/falha]
    end

    subgraph "Controles de Saida Opt-Out"
        OptOutTrigger[Usuario responde PARAR]
        OptOutFunc[opt_out_lead function]
        MarkDelete[data_exclusao_programada<br/>NOW + 30 dias]
    end

    subgraph "Retencao e Descarte"
        RetentionCheck{data_exclusao_programada<br/>< NOW?}
        AutoDelete[DELETE FROM leads<br/>Cron mensal]
        LogCleanup[DELETE whatsapp_envios<br/>>90 dias]
    end

    Consent --> ConsentDate
    ConsentDate --> ConsentOrigin
    ConsentOrigin --> CheckConsent

    CheckConsent -->|false| Block1[Bloqueado: Sem consentimento]
    CheckConsent -->|true| CheckOptOut

    CheckOptOut -->|true| Block2[Bloqueado: Opt-out ativo]
    CheckOptOut -->|false| CheckActivated

    CheckActivated -->|true| Block3[Bloqueado: Ja ativado]
    CheckActivated -->|false| LeadsView

    LeadsView --> SendProcess
    SendProcess --> AuditLog
    AuditLog --> Timestamp
    Timestamp --> StatusLog

    OptOutTrigger --> OptOutFunc
    OptOutFunc --> MarkDelete
    MarkDelete --> RetentionCheck

    RetentionCheck -->|true| AutoDelete
    RetentionCheck -->|false| Wait[Aguarda 30 dias]

    AutoDelete --> LogCleanup

    style Block1 fill:#ffcccc
    style Block2 fill:#ffcccc
    style Block3 fill:#ffcccc
    style AuditLog fill:#ccffcc
    style AutoDelete fill:#ffeecc
```

### Principios LGPD Implementados

1. **Consentimento Explicito**: Campo `consentido` + `data_consentimento` obrigatorios
2. **Finalidade Especifica**: Mensagens apenas para reativacao de alunos
3. **Minimizacao de Dados**: Apenas nome, telefone, email (opcional)
4. **Direito ao Opt-Out**: Funcao `opt_out_lead()` + exclusao em 30 dias
5. **Auditoria Completa**: Tabela `whatsapp_envios` registra todas as acoes
6. **Retencao Limitada**: Exclusao automatica apos opt-out + limpeza de logs antigos

---

## Fluxo de Dados Detalhado

### 1. Ingestao de Dados (Excel -> Supabase)

```mermaid
flowchart LR
    A[Excel: AlunosInativos.xlsx] --> B[processar_inativos.py]
    B --> C{Valida telefone}
    C -->|Invalido| D[Log erro + Skip]
    C -->|Valido| E[Normaliza para +5565XXXX]
    E --> F[Gera INSERT SQL]
    F --> G[inserir_inativos.sql]
    G --> H[Usuario executa no Supabase]
    H --> I[(Tabela leads)]
    I --> J[Trigger: normalize_telefone]
    J --> K[Armazenamento final]
```

### 2. Processamento de Envio (Diario)

```mermaid
flowchart TD
    A[Task Scheduler: 09:00] --> B[enviar_diario.py]
    B --> C[Carrega .env]
    C --> D[Conecta Supabase]
    D --> E[SELECT leads_para_ativar LIMIT 30]
    E --> F{Leads encontrados?}
    F -->|Nao| G[Log: Sem pendencias]
    F -->|Sim| H[Loop por cada lead]
    H --> I[Formata mensagem personalizada]
    I --> J[Converte telefone para WAHA format]
    J --> K[POST /api/sendText]
    K --> L{Status 200?}
    L -->|Sim| M[UPDATE whatsapp_ativado=true]
    L -->|Nao| N[Mantem whatsapp_ativado=false]
    M --> O[INSERT whatsapp_envios status=sucesso]
    N --> P[INSERT whatsapp_envios status=falha]
    O --> Q[Sleep 2s]
    P --> Q
    Q --> R{Mais leads?}
    R -->|Sim| H
    R -->|Nao| S[Log final]
```

### 3. Fluxo de Opt-Out (Futuro)

```mermaid
flowchart TD
    A[Aluno responde PARAR] --> B[WhatsApp Business API]
    B --> C[WAHA Webhook]
    C --> D[webhook_optout.py]
    D --> E{Mensagem contem PARAR?}
    E -->|Nao| F[Ignora]
    E -->|Sim| G[Extrai telefone do chatId]
    G --> H[SELECT opt_out_lead telefone]
    H --> I[UPDATE leads SET opt_out=true]
    I --> J[UPDATE data_exclusao_programada=NOW+30d]
    J --> K[Envia confirmacao ao aluno]
    K --> L[INSERT whatsapp_envios tipo=opt_out]
```

---

## Tecnologias e Versoes

| Tecnologia | Versao | Proposito |
|-----------|--------|-----------|
| Python | 3.10+ | Scripts de automacao |
| PostgreSQL | 15 | Banco de dados (via Supabase) |
| Supabase | Cloud | Backend-as-a-Service |
| WAHA | Latest (devlikeapro/waha) | WhatsApp HTTP API |
| Railway | Cloud | Hosting WAHA container |
| Docker | 20.10+ | Containerizacao local (n8n) |
| n8n | Latest | Automacao visual (opcional) |
| Windows Task Scheduler | Native | Agendamento de tarefas |

---

## Proximos Passos de Arquitetura

1. **Webhook de Opt-Out**: Implementar endpoint para processar respostas "PARAR"
2. **Dashboard Analytics**: Criar painel de metricas (taxa de sucesso, opt-outs, etc)
3. **Multi-Sessao WAHA**: Suportar multiplos numeros WhatsApp
4. **Cache Redis**: Otimizar consultas frequentes ao Supabase
5. **Message Queue**: Usar RabbitMQ/SQS para envios em larga escala
6. **API Gateway**: Expor endpoints REST para integracao externa

---

**Ultima atualizacao**: 2025-10-05
**Versao da arquitetura**: 1.0
**Mantenedor**: Equipe FFGYM
