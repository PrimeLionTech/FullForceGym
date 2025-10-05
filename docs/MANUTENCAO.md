# Guia de Manutencao - FFGYM WhatsApp Reativacao

Tarefas periodicas para manter o sistema funcionando de forma otima e em conformidade.

## Indice

1. [Tarefas Diarias](#tarefas-diarias)
2. [Tarefas Semanais](#tarefas-semanais)
3. [Tarefas Mensais](#tarefas-mensais)
4. [Tarefas Trimestrais](#tarefas-trimestrais)
5. [Tarefas Anuais](#tarefas-anuais)
6. [Manutencao Emergencial](#manutencao-emergencial)
7. [Checklist de Saude do Sistema](#checklist-de-saude-do-sistema)

---

## Tarefas Diarias

### 1. Verificar Execucao Automatica (5 min)

**Objetivo**: Garantir que envios diarios estao ocorrendo.

**Passos**:

1. **Verificar Task Scheduler (Windows)**:
```bash
# Abrir Task Scheduler
Win + R > taskschd.msc

# Localizar tarefa: EnviarWhatsAppDiario
# Verificar "Last Run Result": 0x0 (sucesso)
```

2. **Verificar logs de hoje no Supabase**:
```sql
-- Executar no SQL Editor
SELECT
    COUNT(*) as total_enviados,
    COUNT(*) FILTER (WHERE status_envio = 'sucesso') as sucessos,
    COUNT(*) FILTER (WHERE status_envio = 'falha') as falhas
FROM whatsapp_envios
WHERE DATE(enviado_em) = CURRENT_DATE;
```

**Resultado esperado**:
- Total enviados: ~30 (ou seu LIMITE_DIARIO)
- Sucessos: >90% do total
- Falhas: <10%

**Acao se falhar**:
- Se total = 0: Script nao executou, verificar Task Scheduler
- Se falhas >20%: Verificar WAHA (pode estar desconectado)

### 2. Monitorar Taxa de Sucesso (3 min)

**Objetivo**: Detectar problemas de entrega rapidamente.

**Query**:
```sql
SELECT
    DATE(enviado_em) as data,
    COUNT(*) as total,
    COUNT(*) FILTER (WHERE status_envio = 'sucesso') as ok,
    COUNT(*) FILTER (WHERE status_envio = 'falha') as falha,
    ROUND(COUNT(*) FILTER (WHERE status_envio = 'sucesso') * 100.0 / COUNT(*), 1) as taxa_sucesso
FROM whatsapp_envios
WHERE enviado_em > NOW() - INTERVAL '7 days'
GROUP BY DATE(enviado_em)
ORDER BY DATE(enviado_em) DESC;
```

**Alertas**:
- Taxa < 85%: Investigar logs de erro
- Taxa < 70%: URGENTE - Verificar WAHA e WhatsApp

### 3. Verificar Status WAHA (2 min)

**Comando**:
```bash
# Health check
curl https://seu-waha.railway.app/health

# Status da sessao
curl https://seu-waha.railway.app/api/sessions
```

**Resultado esperado**:
```json
{"status": "ok"}
[{"name":"default","status":"WORKING"}]
```

**Acao se falhar**:
- Status "SCAN_QR_CODE": Escanear QR Code novamente
- Status "FAILED": Redeploy container Railway
- Timeout: Verificar se Railway esta ativo

### 4. Revisar Opt-Outs do Dia (2 min)

**Objetivo**: Monitorar cancelamentos.

**Query**:
```sql
SELECT
    nome,
    telefone,
    data_opt_out
FROM leads
WHERE DATE(data_opt_out) = CURRENT_DATE;
```

**Metricas saudaveis**:
- Opt-outs < 5% dos envios do dia
- Se > 10%: Revisar conteudo da mensagem (pode estar sendo vista como spam)

---

## Tarefas Semanais

### 1. Revisar Taxa de Sucesso Semanal (10 min)

**Objetivo**: Identificar tendencias de degradacao.

**Query de analise**:
```sql
SELECT
    DATE_TRUNC('week', enviado_em) as semana,
    COUNT(*) as total_envios,
    ROUND(AVG(CASE WHEN status_envio = 'sucesso' THEN 100.0 ELSE 0 END), 2) as taxa_sucesso_media,
    COUNT(DISTINCT lead_id) as leads_unicos
FROM whatsapp_envios
WHERE enviado_em > NOW() - INTERVAL '4 weeks'
GROUP BY DATE_TRUNC('week', enviado_em)
ORDER BY semana DESC;
```

**Benchmark**:
- Taxa de sucesso media: >90%
- Leads unicos/semana: Crescendo ou estavel

**Acao se degradacao**:
- Investigar erros comuns (ver tabela de codigos de erro)
- Verificar saude do WAHA (logs Railway)

### 2. Backup do Banco de Dados (15 min)

**Objetivo**: Garantir recuperacao em caso de perda de dados.

**Opcao 1: Backup manual via Supabase**:
1. Dashboard > Database > Backups
2. Click "Create backup"
3. Download local (.sql file)
4. Armazenar em local seguro (Google Drive, Dropbox)

**Opcao 2: Backup automatizado via script**:
```bash
# Instalar pg_dump
# Windows: Incluido no PostgreSQL installer
# Mac: brew install postgresql

# Executar backup
pg_dump -h db.eiqzckhcmmfyddruaxdj.supabase.co \
        -U postgres \
        -d postgres \
        -p 5432 \
        --clean --if-exists \
        -f backup_$(date +%Y%m%d).sql
```

**Agendar backup automatico (Windows Task Scheduler)**:
- Frequencia: Toda sexta-feira 22:00
- Action: Script de backup
- Retencao: Ultimos 4 backups (1 mes)

### 3. Atualizar Lista de Leads (20 min)

**Objetivo**: Adicionar novos alunos inativos.

**Processo**:

1. **Exportar lista atualizada do sistema de gestao**
2. **Processar Excel**:
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
python processar_inativos.py
```

3. **Revisar SQL gerado**:
```bash
notepad inserir_inativos.sql
# Verificar:
# - Numeros de telefone validos (+5565XXXX)
# - Emails validos
# - Sem duplicatas
```

4. **Executar no Supabase**:
- Copiar SQL
- Supabase > SQL Editor > Colar > Run

5. **Verificar insercao**:
```sql
SELECT COUNT(*) FROM leads WHERE DATE(created_at) = CURRENT_DATE;
```

### 4. Limpar Logs Antigos (5 min)

**Objetivo**: Manter banco de dados leve.

**Query de limpeza (manter ultimos 90 dias)**:
```sql
DELETE FROM whatsapp_envios
WHERE enviado_em < NOW() - INTERVAL '90 days';
```

**Verificar tamanho do banco**:
```sql
SELECT
    pg_size_pretty(pg_database_size('postgres')) as tamanho_total,
    (SELECT COUNT(*) FROM leads) as total_leads,
    (SELECT COUNT(*) FROM whatsapp_envios) as total_envios;
```

**Benchmark**:
- Tamanho total: < 100 MB (plano gratuito tem 500 MB)

---

## Tarefas Mensais

### 1. Auditoria LGPD (30 min)

**Objetivo**: Garantir conformidade e processar exclusoes programadas.

**Checklist LGPD**:

1. **Excluir leads com data_exclusao_programada vencida**:
```sql
-- Verificar quantos serao excluidos
SELECT COUNT(*) FROM leads
WHERE data_exclusao_programada IS NOT NULL
  AND data_exclusao_programada < NOW();

-- Executar exclusao
DELETE FROM leads
WHERE data_exclusao_programada IS NOT NULL
  AND data_exclusao_programada < NOW();
-- Cascata automaticamente exclui whatsapp_envios relacionados
```

2. **Revisar consentimentos sem data**:
```sql
SELECT id, nome, telefone FROM leads
WHERE consentido = true AND data_consentimento IS NULL;

-- Corrigir (se aplicavel)
UPDATE leads SET data_consentimento = created_at
WHERE consentido = true AND data_consentimento IS NULL;
```

3. **Gerar relatorio de opt-outs**:
```sql
SELECT
    DATE_TRUNC('month', data_opt_out) as mes,
    COUNT(*) as total_opt_outs,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM leads WHERE whatsapp_ativado = true), 2) as taxa_opt_out
FROM leads
WHERE opt_out = true
GROUP BY DATE_TRUNC('month', data_opt_out)
ORDER BY mes DESC;
```

**Taxa saudavel de opt-out**: < 3% dos ativados

4. **Documentar no ROPA (Registro de Atividades)**:
```markdown
Mes: Outubro/2025
- Total de leads processados: 450
- Novos consentimentos: 120
- Opt-outs processados: 8
- Exclusoes executadas: 12
- Incidentes de seguranca: 0
```

### 2. Atualizar Dependencias Python (20 min)

**Objetivo**: Manter seguranca e corrigir bugs.

**Processo**:

1. **Listar versoes atuais**:
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
pip list
```

2. **Verificar atualizacoes disponiveis**:
```bash
pip list --outdated
```

3. **Atualizar dependencias** (com cautela):
```bash
# Backup primeiro!
copy requirements.txt requirements.txt.backup

# Atualizar pacotes
pip install --upgrade supabase requests python-dotenv openpyxl pandas

# Testar script
python enviar_diario.py --dry-run  # Se implementado
```

4. **Atualizar requirements.txt**:
```bash
pip freeze > requirements.txt
```

5. **Testar sistema completo**:
```bash
# Processar Excel teste
python processar_inativos.py

# Enviar para 1 lead teste
# (modificar temporariamente LIMITE_DIARIO=1)
python enviar_diario.py
```

**Se algo quebrar**: Reverter para versoes anteriores
```bash
pip install -r requirements.txt.backup
```

### 3. Revisar Performance Railway (15 min)

**Objetivo**: Otimizar custos e performance.

**Verificar metricas**:

1. **Acessar Railway Dashboard > Metrics**:
   - CPU usage: Deve estar < 50% na media
   - Memory usage: Deve estar < 80%
   - Network: Monitorar picos

2. **Verificar custos**:
   - Settings > Usage
   - Deve estar < $5/mes (plano gratuito)

3. **Otimizar se necessario**:
   - Se CPU > 70%: Considerar reduzir limite diario
   - Se Memory > 90%: Aumentar memoria (Settings > Resources)
   - Se custo > $5: Revisar configuracao ou considerar alternativas

### 4. Gerar Relatorio Gerencial (20 min)

**Objetivo**: Fornecer insights para tomada de decisao.

**Template de relatorio**:

```markdown
# Relatorio Mensal - Sistema WhatsApp Reativacao
Periodo: Outubro/2025

## Resumo Executivo
- Total de mensagens enviadas: 900
- Taxa de sucesso: 94.2%
- Novos leads adicionados: 120
- Opt-outs: 8 (0.9% dos enviados)

## Metricas Detalhadas
### Envios
| Semana | Enviados | Sucessos | Falhas | Taxa |
|--------|----------|----------|--------|------|
| Sem 1  | 210      | 198      | 12     | 94.3%|
| Sem 2  | 240      | 228      | 12     | 95.0%|
| Sem 3  | 225      | 210      | 15     | 93.3%|
| Sem 4  | 225      | 213      | 12     | 94.7%|

### Performance Tecnica
- Uptime WAHA: 99.8%
- Tempo medio de envio: 1.8s/mensagem
- Erros criticos: 0

### LGPD Compliance
- Solicitacoes de exclusao processadas: 12
- Tempo medio de atendimento: < 24h
- Incidentes: 0

## Recomendacoes
- [X] Manter limite diario em 30
- [ ] Testar nova mensagem A/B
- [ ] Adicionar mais 200 leads ate fim do mes
```

**Query para gerar dados**:
```sql
-- Total de envios no mes
SELECT
    COUNT(*) as total,
    COUNT(*) FILTER (WHERE status_envio = 'sucesso') as sucessos,
    ROUND(AVG(CASE WHEN status_envio = 'sucesso' THEN 100.0 ELSE 0 END), 2) as taxa
FROM whatsapp_envios
WHERE DATE_TRUNC('month', enviado_em) = DATE_TRUNC('month', CURRENT_DATE);
```

---

## Tarefas Trimestrais

### 1. Auditoria de Seguranca (60 min)

**Objetivo**: Identificar e corrigir vulnerabilidades.

**Checklist**:

1. **Revisar credenciais**:
   - [ ] SUPABASE_SERVICE_ROLE nao exposta em logs
   - [ ] Arquivo .env nao commitado no Git
   - [ ] Nenhuma senha hardcoded em scripts

2. **Verificar acessos**:
```sql
-- Listar policies RLS
SELECT * FROM pg_policies WHERE tablename IN ('leads', 'whatsapp_envios');

-- Verificar se service_role tem acesso
-- Testar query com service_role key
```

3. **Revisar logs de acesso Supabase**:
   - Dashboard > Logs > API
   - Procurar por requisicoes suspeitas (401, 403)

4. **Rotacionar chaves** (recomendado a cada 6 meses):
   - Supabase > Settings > API > Reset service_role key
   - Atualizar .env com nova chave
   - Testar sistema

5. **Verificar HTTPS**:
```bash
# Verificar certificado SSL
curl -vI https://seu-waha.railway.app

# Deve mostrar: TLS 1.3, certificado valido
```

### 2. Revisar Arquitetura (45 min)

**Objetivo**: Identificar oportunidades de melhoria.

**Perguntas a responder**:

1. **Escalabilidade**:
   - Quantos leads temos agora vs 3 meses atras?
   - Projecao para proximos 6 meses?
   - Plano gratuito Supabase ainda suporta?

2. **Confiabilidade**:
   - Quantos incidentes tivemos?
   - Downtime total no trimestre?
   - Precisamos de redundancia?

3. **Performance**:
   - Tempo medio de execucao do script?
   - Query mais lenta? (usar EXPLAIN ANALYZE)
   - Indices necessarios?

4. **Custos**:
   - Custo total no trimestre?
   - Custo por mensagem enviada?
   - Opcoes mais baratas disponiveis?

**Documentar decisoes**:
```markdown
# Revisao Arquitetura Q4/2025

## Decisoes
- [ ] Manter plano gratuito Supabase (uso em 15%)
- [X] Upgrade Railway para $10/mes (mais estabilidade)
- [ ] Implementar webhook opt-out (Q1/2026)

## Backlog Tecnico
- Adicionar cache Redis (prioridade baixa)
- Migrar para API oficial WhatsApp (avaliar custos)
- Dashboard de metricas (Metabase)
```

### 3. Treinamento de Equipe (30 min)

**Objetivo**: Garantir que equipe sabe operar o sistema.

**Topicos a cobrir**:

1. **Como adicionar novos leads**
2. **Como processar opt-out manual**
3. **Como verificar logs**
4. **O que fazer se WAHA desconectar**
5. **Contatos de suporte**

**Criar SOP (Standard Operating Procedure)**:
```markdown
# SOP: Processar Opt-Out Manual

1. Receber solicitacao do aluno (email/telefone)
2. Acessar Supabase SQL Editor
3. Executar: SELECT opt_out_lead('+5565XXXX')
4. Confirmar: SELECT opt_out FROM leads WHERE telefone = '+5565XXXX'
5. Responder aluno: "Solicitacao processada. Dados excluidos em 30 dias."
6. Registrar no planilha de opt-outs
```

---

## Tarefas Anuais

### 1. Revisao Completa LGPD (120 min)

**Objetivo**: Auditoria anual de conformidade.

**Checklist Completo**:

1. **Documentacao**:
   - [ ] ROPA atualizado
   - [ ] Politica de Privacidade revisada
   - [ ] Termos de Consentimento atualizados
   - [ ] DPO designado e treinado

2. **Processos**:
   - [ ] Procedimento de opt-out testado
   - [ ] Procedimento de portabilidade testado
   - [ ] Procedimento de correcao testado
   - [ ] Procedimento de exclusao testado

3. **Tecnico**:
   - [ ] RLS habilitado em todas as tabelas
   - [ ] Logs de auditoria completos
   - [ ] Backups funcionando
   - [ ] Criptografia em transito e repouso

4. **Relatorio para ANPD** (se solicitado):
```markdown
# Relatorio Anual de Tratamento de Dados Pessoais
Ano: 2025
Controlador: [NOME DA EMPRESA]
DPO: [NOME E CONTATO]

## Dados Tratados
- Categorias: Nome, telefone, email
- Titulares: Leads/prospects de academia
- Base legal: Consentimento (Art. 7, I)

## Atividades
- Total de titulares: 1.250
- Novos consentimentos: 680
- Opt-outs processados: 45
- Exclusoes executadas: 52
- Solicitacoes de portabilidade: 3
- Incidentes de seguranca: 0

## Compartilhamento
- Supabase (subprocessador - hospedagem banco)
- Railway (subprocessador - hospedagem WAHA)
- WAHA (processador - envio mensagens)

## Medidas de Seguranca
- RLS habilitado
- HTTPS obrigatorio
- Logs de auditoria
- Backups semanais
- Retencao limitada (90 dias logs, 30 dias opt-out)
```

### 2. Renovar Certificados e Chaves (30 min)

**Objetivo**: Manter seguranca maxima.

**Tarefas**:

1. **Rotacionar Supabase service_role key**:
   - Settings > API > Reset
   - Atualizar .env
   - Testar conexao

2. **Verificar certificados SSL**:
   - Railway automaticamente renova (Let's Encrypt)
   - Supabase automaticamente renova
   - Apenas verificar validade

3. **Revisar senhas**:
   - Senha do banco Supabase (se aplicavel)
   - Credenciais GitHub (se usando CI/CD)

### 3. Planejamento para Proximo Ano (60 min)

**Objetivo**: Definir roadmap.

**Template**:

```markdown
# Roadmap 2026 - Sistema WhatsApp Reativacao

## Q1 2026
- [ ] Implementar webhook opt-out automatico
- [ ] Adicionar testes A/B de mensagens
- [ ] Criar dashboard de metricas (Metabase)

## Q2 2026
- [ ] Migrar para API oficial WhatsApp (avaliar custos)
- [ ] Adicionar suporte a mensagens com imagem
- [ ] Implementar segmentacao avancada

## Q3 2026
- [ ] Integracao com sistema de gestao (API)
- [ ] Multi-unidade (suporte a varias academias)
- [ ] Mobile app para gestao

## Q4 2026
- [ ] Machine Learning para melhor horario de envio
- [ ] Analise de sentimento nas respostas
- [ ] Relatorios avancados
```

---

## Manutencao Emergencial

### Quando Executar

Execute manutencao emergencial se:
- Taxa de sucesso < 50%
- WAHA desconectado por > 6 horas
- Supabase inacessivel
- Violacao de seguranca detectada

### Procedimento de Emergencia

#### 1. WAHA Completamente Offline

**Diagnostico rapido**:
```bash
curl https://seu-waha.railway.app/health
# Se timeout: container crashed
```

**Recuperacao**:
1. Railway > Deployments > Latest > Restart
2. Aguardar 2 min
3. Verificar logs para QR Code
4. Escanear QR Code
5. Validar: `curl .../api/sessions`

**Se nao resolver**: Redeploy completo
```
Railway > Deployments > ... > Redeploy
```

#### 2. Supabase Database Corrupted

**Sintomas**: Queries retornando erro, dashboard inacessivel

**Recuperacao**:
1. Acessar Supabase > Database > Backups
2. Restore ultimo backup automatico
3. Ou: Restore backup manual (baixado semanalmente)

**Prevencao**: Manter backups semanais locais

#### 3. Mensagens Enviadas para Leads Errados

**Causa**: Bug em script ou dados corrompidos

**Mitigacao Imediata**:
1. Pausar Task Scheduler
2. Identificar leads afetados:
```sql
SELECT * FROM whatsapp_envios
WHERE DATE(enviado_em) = CURRENT_DATE;
```
3. Enviar mensagem de desculpas (manual)
4. Marcar como opt-out se solicitado
5. Corrigir bug antes de reativar

#### 4. Credenciais Vazadas

**Se .env ou service_role key exposto publicamente**:

**Acao Imediata** (< 30 min):
1. Rotacionar Supabase service_role: Settings > API > Reset
2. Remover .env de repositorio publico (se commitado)
3. Invalidar commit: `git filter-branch` ou GitHub support
4. Atualizar .env local com nova chave
5. Verificar logs Supabase para acessos suspeitos

**Acao Subsequente** (< 24h):
1. Revisar todos os acessos no periodo
2. Verificar integridade dos dados
3. Notificar titulares se dados foram acessados (LGPD)
4. Documentar incidente

---

## Checklist de Saude do Sistema

Execute este checklist mensalmente para diagnostico rapido.

### Sistema Operacional

- [ ] Task Scheduler: Ultima execucao sucesso (0x0)
- [ ] Python: Versao 3.8+ instalada
- [ ] Dependencias: Atualizadas e sem CVEs criticos
- [ ] .env: Presente e com todas as variaveis

### Supabase

- [ ] Banco acessivel (query teste executada)
- [ ] Espaco usado < 80% do limite (500 MB free tier)
- [ ] Backups semanais configurados
- [ ] RLS habilitado em leads e whatsapp_envios
- [ ] Indices presentes (idx_leads_composite, etc)

### WAHA / Railway

- [ ] Container status: Active
- [ ] Health check retorna 200 OK
- [ ] Sessao default: WORKING
- [ ] Uso de memoria < 80%
- [ ] Custo mensal < $5 (ou orcamento definido)

### Metricas de Negocio

- [ ] Taxa de sucesso 7 dias: >90%
- [ ] Taxa de opt-out mensal: <3%
- [ ] Leads pendentes > 0 (se aplicavel)
- [ ] Tempo medio de resposta opt-out: <24h

### LGPD Compliance

- [ ] Nenhum lead com data_exclusao_programada vencida
- [ ] Todos os leads tem data_consentimento
- [ ] Funcao opt_out_lead() testada no mes
- [ ] ROPA atualizado

### Seguranca

- [ ] Nenhuma credencial exposta em logs
- [ ] .env nao commitado no Git
- [ ] Certificados SSL validos (Supabase, Railway)
- [ ] Nenhum acesso nao-autorizado detectado

---

## Ferramentas de Monitoramento

### Script de Health Check Automatico

Criar `scripts/health_check.py`:

```python
import os
import requests
from supabase import create_client
from datetime import datetime, timedelta

def health_check():
    print("=== Health Check FFGYM WhatsApp ===")
    print(f"Executado em: {datetime.now()}")

    # 1. Verificar WAHA
    try:
        waha_url = os.getenv("WAHA_BASE_URL")
        response = requests.get(f"{waha_url}/health", timeout=5)
        if response.status_code == 200:
            print("✓ WAHA: OK")
        else:
            print(f"✗ WAHA: Status {response.status_code}")
    except Exception as e:
        print(f"✗ WAHA: Erro - {e}")

    # 2. Verificar Supabase
    try:
        supabase = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_SERVICE_ROLE")
        )
        result = supabase.table("leads").select("count", count="exact").execute()
        print(f"✓ Supabase: OK ({result.count} leads)")
    except Exception as e:
        print(f"✗ Supabase: Erro - {e}")

    # 3. Verificar envios hoje
    try:
        hoje = datetime.now().date()
        result = supabase.table("whatsapp_envios") \
            .select("*") \
            .gte("enviado_em", str(hoje)) \
            .execute()
        total = len(result.data)
        sucessos = sum(1 for r in result.data if r["status_envio"] == "sucesso")
        taxa = (sucessos / total * 100) if total > 0 else 0
        print(f"✓ Envios hoje: {total} ({taxa:.1f}% sucesso)")
    except Exception as e:
        print(f"✗ Envios: Erro - {e}")

if __name__ == "__main__":
    health_check()
```

**Executar diariamente**:
```bash
python health_check.py
```

**Ou agendar no Task Scheduler**: Diariamente as 18:00

---

## Contatos de Suporte

**Suporte Tecnico**:
- Supabase: https://supabase.com/dashboard/support
- Railway: https://railway.app/help
- WAHA: https://github.com/devlikeapro/waha/issues

**Documentacao**:
- Supabase Docs: https://supabase.com/docs
- WAHA Docs: https://waha.devlike.pro/docs
- Railway Docs: https://docs.railway.app

**Comunidade**:
- Discord Supabase: https://discord.supabase.com
- Discord Railway: https://discord.gg/railway

---

**Ultima atualizacao**: 2025-10-05
**Versao**: 1.0
**Responsavel**: Equipe FFGYM
