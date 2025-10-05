# Checklist de Otimizações - Sistema WhatsApp

## ✅ Arquivos Criados

### Módulos Utilitários
- [ ] `scripts/utils.py` - 9 funções compartilhadas
- [ ] `scripts/config.py` - Configuração centralizada
- [ ] `scripts/logger.py` - Logging estruturado
- [ ] `scripts/waha_client.py` - Cliente WAHA com retry/circuit breaker

### Scripts Principais
- [ ] `scripts/enviar_diario_otimizado.py` - Envio otimizado
- [ ] `scripts/validar_numeros.py` - Validador de telefones
- [ ] `scripts/relatorio_diario.py` - Gerador de relatórios HTML
- [ ] `scripts/limpar_leads_invalidos.py` - Limpeza de leads
- [ ] `scripts/webhook_parar.py` - Webhook opt-out LGPD

### Documentação
- [ ] `OTIMIZACOES_SCRIPTS.md` - Análise técnica completa
- [ ] `QUICK_START_OTIMIZADO.md` - Guia rápido
- [ ] `RESUMO_OTIMIZACOES.md` - Resumo executivo
- [ ] `CHECKLIST_OTIMIZACOES.md` - Este checklist
- [ ] `scripts/requirements.txt` - Atualizado com comentários

---

## ✅ Testes de Validação

### 1. Instalação
```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
pip install -r requirements.txt
```
- [ ] Todas as dependências instaladas sem erros
- [ ] Versões corretas (supabase==2.3.4, requests==2.31.0, etc.)

### 2. Configuração
```bash
python -c "from config import Config; valid, erros = Config.validar(); print('OK' if valid else '\n'.join(erros))"
```
- [ ] Configuração validada com sucesso
- [ ] Variáveis de ambiente carregadas corretamente
- [ ] SUPABASE_URL presente e válida
- [ ] SUPABASE_SERVICE_ROLE presente e válida
- [ ] WAHA_BASE_URL presente e válida

### 3. Módulos Utilitários
```bash
# Teste rápido de utils.py
python -c "from utils import normalizar_telefone; print(normalizar_telefone('(65) 99999-9999'))"
# Esperado: +5565999999999
```
- [ ] `utils.py` importa sem erros
- [ ] `normalizar_telefone()` funciona corretamente
- [ ] `normalizar_chat_id()` retorna formato correto
- [ ] `formatar_data()` formata datas ISO

```bash
# Teste de logger.py
python -c "from logger import criar_logger; logger = criar_logger('teste'); logger.info('Teste OK')"
# Esperado: timestamp - teste - INFO - Teste OK
```
- [ ] `logger.py` importa sem erros
- [ ] Logging estruturado funciona
- [ ] Níveis de log (DEBUG, INFO, ERROR) funcionam

```bash
# Teste de waha_client.py (sem fazer chamadas reais)
python -c "from waha_client import WAHAClient; client = WAHAClient(); print('OK')"
```
- [ ] `waha_client.py` importa sem erros
- [ ] Circuit breaker inicializa corretamente
- [ ] Configurações carregadas

### 4. Conectividade
```bash
# Teste Supabase
python teste_supabase.py
```
- [ ] Conecta ao Supabase com sucesso
- [ ] Tabela `leads` acessível
- [ ] Query executada sem erros

```bash
# Teste WAHA (se disponível)
python -c "from waha_client import WAHAClient; c = WAHAClient(); print('Health:', c.verificar_saude())"
```
- [ ] WAHA health check funciona
- [ ] Status da sessão retornado

### 5. Validação de Números
```bash
python validar_numeros.py
```
- [ ] Script executa sem erros
- [ ] Relatório gerado corretamente
- [ ] Números inválidos identificados (se houver)
- [ ] Duplicados detectados (se houver)
- [ ] Estatísticas corretas (total, válidos, inválidos)

### 6. Envio Otimizado (Teste com 1 lead)
```bash
# Editar .env temporariamente: LIMITE_DIARIO=1
python enviar_diario_otimizado.py
```
- [ ] Script executa sem erros
- [ ] Validação de ambiente OK
- [ ] Conexão Supabase OK
- [ ] Conexão WAHA OK
- [ ] Lead buscado corretamente
- [ ] Mensagem enviada (ou erro registrado)
- [ ] Log registrado em `whatsapp_envios`
- [ ] Lead marcado como `whatsapp_ativado=true` (se sucesso)
- [ ] Resumo exibido corretamente

### 7. Relatório Diário
```bash
python relatorio_diario.py
```
- [ ] Script executa sem erros
- [ ] Arquivo HTML gerado (`relatorio_YYYYMMDD.html`)
- [ ] HTML abre no navegador
- [ ] Estatísticas corretas (total, sucessos, falhas, taxa)
- [ ] Tabela de envios populada
- [ ] Design responsivo funciona

### 8. Limpeza de Leads (Teste em modo marcar)
```bash
python limpar_leads_invalidos.py --max-tentativas 3 --modo marcar
```
- [ ] Script executa sem erros
- [ ] Leads problemáticos identificados (se houver)
- [ ] Confirmação interativa funciona
- [ ] Modo 'marcar' funciona (`opt_out=true`)
- [ ] Resumo exibido corretamente

### 9. Webhook Opt-Out (Teste standalone)
```bash
python webhook_parar.py --modo teste
```
- [ ] Script executa sem erros
- [ ] Payload de teste processado
- [ ] Palavra-chave "PARAR" detectada
- [ ] Telefone extraído corretamente
- [ ] Lead buscado (se existir)
- [ ] Resultado exibido

---

## ✅ Testes de Funcionalidades

### Retry Logic
```bash
# Simular falha de rede (desconectar internet temporariamente)
# Executar envio_diario_otimizado.py
# Reconectar internet
```
- [ ] Retry automático funciona
- [ ] Backoff exponencial aplicado (2s, 4s, 8s)
- [ ] Logs de tentativas registrados
- [ ] Mensagem enviada após reconexão

### Circuit Breaker
```bash
# Desligar WAHA (Railway)
# Executar envio_diario_otimizado.py com múltiplos leads
```
- [ ] Circuit breaker abre após 5 falhas
- [ ] Requisições bloqueadas durante timeout
- [ ] Estado OPEN registrado em logs
- [ ] Recuperação automática após timeout

### Logging
```bash
# Editar .env: LOG_LEVEL=DEBUG
# Executar qualquer script
```
- [ ] Logs DEBUG exibidos
- [ ] Timestamps presentes
- [ ] Nome do módulo presente
- [ ] Níveis corretos (DEBUG, INFO, WARNING, ERROR)

---

## ✅ Testes de Integração

### Fluxo Completo de Envio
1. **Importar leads:**
   ```bash
   python processar_inativos.py
   # Executar SQL no Supabase
   ```
   - [ ] Leads importados com sucesso

2. **Validar números:**
   ```bash
   python validar_numeros.py
   ```
   - [ ] Validação executada
   - [ ] Relatório gerado

3. **Limpar inválidos:**
   ```bash
   python limpar_leads_invalidos.py --max-tentativas 3 --modo marcar
   ```
   - [ ] Inválidos marcados

4. **Executar envio:**
   ```bash
   python enviar_diario_otimizado.py
   ```
   - [ ] Envios executados
   - [ ] Taxa de sucesso >90%

5. **Gerar relatório:**
   ```bash
   python relatorio_diario.py
   ```
   - [ ] Relatório gerado
   - [ ] Estatísticas corretas

### Fluxo de Opt-Out
1. **Iniciar webhook:**
   ```bash
   python webhook_parar.py --modo flask --porta 5000
   ```
   - [ ] Servidor iniciado

2. **Simular mensagem "PARAR":**
   ```bash
   curl -X POST http://localhost:5000/webhook/whatsapp \
     -H "Content-Type: application/json" \
     -d '{"chatId": "5565999999999@c.us", "text": "PARAR"}'
   ```
   - [ ] Webhook processado
   - [ ] Lead marcado como `opt_out=true`
   - [ ] Log registrado

---

## ✅ Testes de Performance

### Benchmark de Envio
```bash
# Configurar LIMITE_DIARIO=30
# Medir tempo de execução
time python enviar_diario_otimizado.py
```
- [ ] Tempo de execução <5min para 30 leads
- [ ] Taxa de sucesso >90%
- [ ] Memória estável (<200MB)
- [ ] Sem memory leaks

### Benchmark de Relatório
```bash
# Gerar relatório de dia com muitos envios
time python relatorio_diario.py
```
- [ ] Tempo de execução <30s
- [ ] HTML gerado corretamente
- [ ] Todos os envios incluídos

---

## ✅ Testes de Regressão

### Scripts Originais Ainda Funcionam
- [ ] `teste_envio.py` executa sem erros
- [ ] `validar_sistema.py` executa sem erros
- [ ] `processar_inativos.py` executa sem erros
- [ ] `enviar_diario.py` (original) ainda funciona

### Compatibilidade
- [ ] `.env` não foi alterado (só adições)
- [ ] Banco de dados não foi alterado
- [ ] Esquema Supabase não foi alterado
- [ ] API WAHA não foi alterada

---

## ✅ Testes de Segurança

### Credenciais
- [ ] `.env` não está no git (verificar `.gitignore`)
- [ ] Logs não expõem `SUPABASE_SERVICE_ROLE`
- [ ] Logs não expõem `WAHA_API_KEY`
- [ ] Relatórios HTML não expõem credenciais

### Validação de Input
- [ ] Telefones validados antes de salvar
- [ ] SQL escapado corretamente (sem SQL injection)
- [ ] Webhook valida payload antes de processar

### LGPD Compliance
- [ ] Opt-out funciona corretamente
- [ ] Logs de opt-out registrados
- [ ] Consentimento verificado antes de enviar
- [ ] Dados pessoais não expostos em logs públicos

---

## ✅ Documentação

### Arquivos de Documentação
- [ ] `OTIMIZACOES_SCRIPTS.md` completo e legível
- [ ] `QUICK_START_OTIMIZADO.md` fácil de seguir
- [ ] `RESUMO_OTIMIZACOES.md` com métricas corretas
- [ ] `CHECKLIST_OTIMIZACOES.md` (este arquivo)

### Código Documentado
- [ ] Todos os módulos têm docstrings
- [ ] Todas as funções têm docstrings
- [ ] Exemplos de uso nos docstrings
- [ ] Type hints presentes

---

## ✅ Deploy

### Ambiente de Produção
- [ ] Código versionado (git commit)
- [ ] Backup do código original criado
- [ ] `.env` configurado corretamente
- [ ] Task Scheduler atualizado (se aplicável)
- [ ] Webhook configurado no WAHA (se aplicável)

### Monitoramento
- [ ] Logs sendo gerados corretamente
- [ ] Relatórios diários funcionando
- [ ] Alertas configurados (opcional)
- [ ] Health checks funcionando

---

## ✅ Métricas de Sucesso

### Primeira Semana
- [ ] Taxa de sucesso >90% em todos os dias
- [ ] Tempo de debugging <10min total
- [ ] Zero erros críticos
- [ ] Opt-outs processados automaticamente (se aplicável)

### Primeiro Mês
- [ ] Taxa de sucesso média >92%
- [ ] Banco de dados limpo (sem inválidos)
- [ ] Relatórios gerados diariamente
- [ ] Sistema estável (sem intervenções manuais)

---

## 📊 Scorecard Final

**Módulos Utilitários:** ___/4 ✅
**Scripts Principais:** ___/5 ✅
**Documentação:** ___/4 ✅
**Testes de Validação:** ___/9 ✅
**Testes de Funcionalidades:** ___/3 ✅
**Testes de Integração:** ___/2 ✅
**Testes de Performance:** ___/2 ✅
**Testes de Regressão:** ___/2 ✅
**Testes de Segurança:** ___/3 ✅
**Deploy:** ___/2 ✅

**Total:** ___/36 ✅

### Classificação
- **36/36 (100%):** ⭐⭐⭐⭐⭐ Excelente - Pronto para produção
- **32-35 (89-97%):** ⭐⭐⭐⭐ Muito bom - Pequenos ajustes necessários
- **28-31 (78-86%):** ⭐⭐⭐ Bom - Alguns itens precisam atenção
- **<28 (<78%):** ⚠️ Requer revisão - Muitos itens faltando

---

**Data de verificação:** _____________
**Verificado por:** _____________
**Status:** [ ] Aprovado [ ] Pendente [ ] Reprovado
**Observações:**
_________________________________________
_________________________________________
_________________________________________
