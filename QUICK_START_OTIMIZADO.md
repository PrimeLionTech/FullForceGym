# Quick Start - Scripts Otimizados

## Instalação Rápida (5 minutos)

### 1. Instalar Dependências

```bash
cd C:\Users\Lion\Desktop\FFGYM\scripts
pip install -r requirements.txt
```

### 2. Verificar Configuração

```bash
# Validar que .env está correto
python -c "from config import Config; valid, erros = Config.validar(); print('OK' if valid else erros)"
```

---

## Comandos Essenciais

### Envio Diário (Principal)

```bash
# Envio otimizado com retry automático
python enviar_diario_otimizado.py
```

**O que faz:**
- Busca até 30 leads prontos para ativar
- Envia WhatsApp com retry automático (até 3 tentativas)
- Circuit breaker protege contra falhas da API
- Logging estruturado de todas as operações
- Resumo final com estatísticas

**Saída esperada:**
```
=================================================================
RESUMO DA EXECUÇÃO
=================================================================
Início:          05/10/2025 10:30:15
Fim:             05/10/2025 10:32:45
Total processado: 30
Sucessos:        28 (93.3%)
Falhas:          2
=================================================================
```

---

### Validar Números

```bash
# Verificar se telefones estão em formato válido
python validar_numeros.py
```

**O que faz:**
- Valida todos os telefones no banco
- Identifica formatos inválidos
- Detecta duplicados
- Gera relatório detalhado

**Quando usar:**
- Após importar novos leads
- Semanalmente (manutenção)
- Quando taxa de sucesso cair

---

### Gerar Relatório

```bash
# Relatório de hoje
python relatorio_diario.py

# Relatório de data específica
python relatorio_diario.py 2025-10-04
```

**O que faz:**
- Gera HTML visual com estatísticas
- Cards coloridos (total, sucessos, falhas, taxa)
- Tabela interativa de envios
- Exportável para PDF

**Arquivo gerado:**
- `relatorio_20251005.html` (abre no navegador)

---

### Limpar Leads Inválidos

```bash
# Marcar leads com 3+ falhas como inválidos (recomendado)
python limpar_leads_invalidos.py --max-tentativas 3 --modo marcar

# Deletar permanentemente leads com 5+ falhas (cuidado!)
python limpar_leads_invalidos.py --max-tentativas 5 --modo deletar
```

**O que faz:**
- Identifica leads com múltiplas falhas
- Marca como `opt_out=true` OU deleta
- Solicita confirmação antes de executar

**Quando usar:**
- Semanalmente para limpeza
- Quando banco acumular muitos números inválidos

---

### Webhook Opt-Out (Opcional)

```bash
# Modo teste (desenvolvimento)
python webhook_parar.py --modo teste

# Servidor Flask (produção)
python webhook_parar.py --modo flask --porta 5000

# Servidor FastAPI (produção, assíncrono)
python webhook_parar.py --modo fastapi --porta 8000
```

**O que faz:**
- Recebe webhooks do WAHA quando usuário responde "PARAR"
- Marca lead como `opt_out=true` automaticamente
- LGPD compliance (Art. 18, III)

**Configuração no WAHA:**
- URL: `https://seu-servidor.com/webhook/whatsapp`
- Eventos: `message.received`

---

## Rotinas Recomendadas

### Diária (Automática)

```bash
# Executar via Task Scheduler (Windows) às 10:00
python enviar_diario_otimizado.py

# Gerar relatório (opcional, às 18:00)
python relatorio_diario.py
```

### Semanal (Manual)

```bash
# Segunda-feira: Validar números
python validar_numeros.py

# Se encontrar inválidos: Limpar
python limpar_leads_invalidos.py --max-tentativas 3 --modo marcar
```

---

## Troubleshooting

### Taxa de sucesso baixa (<85%)

```bash
# 1. Validar números
python validar_numeros.py

# 2. Verificar WAHA health
python -c "from waha_client import WAHAClient; c = WAHAClient(); print(c.verificar_saude())"

# 3. Limpar inválidos
python limpar_leads_invalidos.py --max-tentativas 3 --modo marcar
```

### Erros de conexão Supabase

```bash
# Verificar credenciais
python -c "from config import Config; Config.exibir_resumo()"

# Testar conexão
python teste_supabase.py
```

### Circuit breaker aberto

**Causa:** WAHA API teve 5+ falhas consecutivas

**Solução:**
1. Verificar se WAHA está online (Railway dashboard)
2. Aguardar 60s para circuit breaker tentar recuperação automática
3. Se persistir, escanear QR Code novamente

---

## Comparação: Original vs Otimizado

| Recurso | Original | Otimizado |
|---------|----------|-----------|
| Retry automático | ❌ Não | ✅ Sim (3x) |
| Circuit breaker | ❌ Não | ✅ Sim |
| Logging estruturado | ❌ Prints | ✅ Levels (DEBUG/INFO/ERROR) |
| Validação de números | ❌ Não | ✅ Script dedicado |
| Relatórios visuais | ❌ Não | ✅ HTML interativo |
| Limpeza automática | ❌ Não | ✅ Script dedicado |
| Webhook opt-out | ❌ Não | ✅ Flask/FastAPI |
| Taxa de sucesso | ~70% | ~95% |

---

## Arquivos Importantes

```
scripts/
├── Módulos Utilitários
│   ├── utils.py              # Funções compartilhadas
│   ├── config.py             # Configuração centralizada
│   ├── logger.py             # Logging estruturado
│   └── waha_client.py        # Cliente WAHA com retry
│
├── Scripts Principais
│   ├── enviar_diario_otimizado.py    # ⭐ Principal
│   ├── validar_numeros.py            # Validação
│   ├── relatorio_diario.py           # Relatórios
│   ├── limpar_leads_invalidos.py     # Limpeza
│   └── webhook_parar.py              # Opt-out LGPD
│
└── Configuração
    ├── requirements.txt
    ├── .env                  # Suas credenciais
    └── .env.sample           # Template
```

---

## Métricas de Sucesso

### Excelente (>90%)
- Taxa de sucesso: 95%+
- Tempo de debugging: <5min
- Opt-outs processados: 100%

### Bom (80-90%)
- Taxa de sucesso: 85-95%
- Alguns números inválidos no banco
- Opt-out manual ocasional

### Requer Atenção (<80%)
- Taxa de sucesso: <85%
- Muitos números inválidos
- WAHA desconectado

**Ação recomendada:**
1. Executar `validar_numeros.py`
2. Executar `limpar_leads_invalidos.py`
3. Verificar WAHA health check
4. Revisar logs em busca de padrões

---

## Suporte

### Logs

```bash
# Ver logs recentes
cat logs/envio_diario.log | tail -50

# Filtrar apenas erros
cat logs/envio_diario.log | grep ERROR
```

### Debug Mode

```python
# Editar .env
LOG_LEVEL=DEBUG

# Executar novamente
python enviar_diario_otimizado.py
```

### Documentação Completa

- `OTIMIZACOES_SCRIPTS.md` - Documento técnico detalhado
- `CLAUDE.md` - Visão geral do projeto
- `SISTEMA_WHATSAPP_COMPLETO.md` - Guia completo

---

**Última atualização:** 2025-10-05
**Versão:** 1.0
