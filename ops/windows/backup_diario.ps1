# ============================================================
# PowerShell Script - Backup Diario Automatizado
# ============================================================
# Executa: Diariamente as 23:00 via Task Scheduler
# Funcao: Exporta dados Supabase, backup de configs, compacta
# ============================================================

param(
    [string]$BaseDir = "C:\Users\Lion\Desktop\FFGYM",
    [string]$BackupDir = "C:\Backups\FFGYM",
    [int]$RetentionDays = 7
)

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$BackupName = "backup_$Timestamp"
$TempDir = Join-Path $env:TEMP $BackupName
$EnvFile = Join-Path $BaseDir "ops\.env"
$LogFile = Join-Path $BaseDir "logs\backup_$Timestamp.log"

# Funcao para log
function Write-Log {
    param([string]$Message, [string]$Level = "INFO")

    $LogEntry = "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] [$Level] $Message"
    Add-Content -Path $LogFile -Value $LogEntry

    $Color = switch ($Level) {
        "ERROR" { "Red" }
        "WARN"  { "Yellow" }
        "SUCCESS" { "Green" }
        default { "White" }
    }
    Write-Host $LogEntry -ForegroundColor $Color
}

Write-Log "=== Iniciando Backup Diario ===" "INFO"

# Criar diretorios
if (-not (Test-Path $BackupDir)) {
    New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null
    Write-Log "Diretorio de backup criado: $BackupDir" "INFO"
}

if (-not (Test-Path $TempDir)) {
    New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
    Write-Log "Diretorio temporario criado: $TempDir" "INFO"
}

# 1. Backup do arquivo .env (removendo valores sensiveis)
Write-Log "Fazendo backup do .env (sanitizado)..." "INFO"

if (Test-Path $EnvFile) {
    try {
        $EnvBackupPath = Join-Path $TempDir ".env.backup"
        $EnvContent = Get-Content $EnvFile

        # Sanitizar valores sensiveis (substituir valores por ***)
        $SanitizedContent = $EnvContent | ForEach-Object {
            if ($_ -match '^(SUPABASE_SERVICE_ROLE|WAHA_API_KEY|SMTP_PASSWORD)=(.+)$') {
                "$($matches[1])=***REDACTED***"
            } else {
                $_
            }
        }

        Set-Content -Path $EnvBackupPath -Value $SanitizedContent
        Write-Log "Backup do .env criado (sanitizado)" "SUCCESS"
    } catch {
        Write-Log "Erro ao fazer backup do .env: $($_.Exception.Message)" "ERROR"
    }
} else {
    Write-Log "Arquivo .env nao encontrado, pulando..." "WARN"
}

# 2. Backup dos scripts Python
Write-Log "Fazendo backup dos scripts..." "INFO"

$ScriptsDir = Join-Path $BaseDir "scripts"
$ScriptsBackupDir = Join-Path $TempDir "scripts"

if (Test-Path $ScriptsDir) {
    try {
        Copy-Item -Path $ScriptsDir -Destination $ScriptsBackupDir -Recurse -Force
        Write-Log "Scripts copiados para backup" "SUCCESS"
    } catch {
        Write-Log "Erro ao copiar scripts: $($_.Exception.Message)" "ERROR"
    }
} else {
    Write-Log "Diretorio de scripts nao encontrado" "WARN"
}

# 3. Backup do schema Supabase
Write-Log "Fazendo backup do schema Supabase..." "INFO"

$SchemaFile = Join-Path $BaseDir "supabase\schema.sql"
if (Test-Path $SchemaFile) {
    Copy-Item -Path $SchemaFile -Destination (Join-Path $TempDir "schema.sql") -Force
    Write-Log "Schema SQL copiado" "SUCCESS"
} else {
    Write-Log "Schema SQL nao encontrado" "WARN"
}

# 4. Exportar dados do Supabase (via Python)
Write-Log "Exportando dados do Supabase..." "INFO"

if (Test-Path $EnvFile) {
    # Criar script Python temporario para exportar dados
    $ExportScript = @"
import os
import sys
import csv
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client

# Carregar variaveis de ambiente
load_dotenv('$($EnvFile.Replace('\', '\\'))')

SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE')

if not SUPABASE_URL or not SUPABASE_KEY:
    print('[ERRO] Variaveis SUPABASE nao configuradas')
    sys.exit(1)

try:
    client = create_client(SUPABASE_URL, SUPABASE_KEY)

    # Exportar tabela leads
    leads = client.table('leads').select('*').execute()

    csv_path = r'$($TempDir)\leads_export.csv'

    if leads.data:
        keys = leads.data[0].keys()

        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(leads.data)

        print(f'[SUCCESS] {len(leads.data)} leads exportados para {csv_path}')
    else:
        print('[WARN] Nenhum lead encontrado para exportar')

    # Exportar historico de envios (ultimos 30 dias)
    envios = client.table('whatsapp_envios').select('*').gte('enviado_em', datetime.now().strftime('%Y-%m-%d')).execute()

    csv_envios_path = r'$($TempDir)\whatsapp_envios_export.csv'

    if envios.data:
        keys = envios.data[0].keys()

        with open(csv_envios_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(envios.data)

        print(f'[SUCCESS] {len(envios.data)} envios exportados para {csv_envios_path}')
    else:
        print('[WARN] Nenhum envio encontrado para exportar')

    sys.exit(0)

except Exception as e:
    print(f'[ERRO] Falha ao exportar dados: {str(e)}')
    sys.exit(1)
"@

    $TempPyScript = Join-Path $env:TEMP "supabase_export.py"
    Set-Content -Path $TempPyScript -Value $ExportScript

    try {
        $ExportOutput = & python $TempPyScript 2>&1
        $ExportOutput | ForEach-Object { Write-Log $_ "INFO" }

        if ($LASTEXITCODE -eq 0) {
            Write-Log "Dados exportados com sucesso" "SUCCESS"
        } else {
            Write-Log "Falha ao exportar dados do Supabase" "ERROR"
        }
    } catch {
        Write-Log "Erro ao executar script de exportacao: $($_.Exception.Message)" "ERROR"
    } finally {
        Remove-Item $TempPyScript -Force -ErrorAction SilentlyContinue
    }
} else {
    Write-Log "Arquivo .env nao encontrado, pulando exportacao Supabase" "WARN"
}

# 5. Copiar ultimos 3 logs
Write-Log "Copiando logs recentes..." "INFO"

$LogsDir = Join-Path $BaseDir "logs"
$LogsBackupDir = Join-Path $TempDir "logs"

if (Test-Path $LogsDir) {
    New-Item -ItemType Directory -Path $LogsBackupDir -Force | Out-Null

    $RecentLogs = Get-ChildItem -Path $LogsDir -Filter "envio_*.log" -File |
                  Sort-Object LastWriteTime -Descending |
                  Select-Object -First 3

    foreach ($Log in $RecentLogs) {
        Copy-Item -Path $Log.FullName -Destination $LogsBackupDir -Force
    }

    Write-Log "Copiados $($RecentLogs.Count) logs recentes" "SUCCESS"
}

# 6. Criar arquivo de metadados
Write-Log "Criando arquivo de metadados..." "INFO"

$MetadataFile = Join-Path $TempDir "backup_metadata.txt"
$Metadata = @"
FFGYM - Backup Automatico
=========================

Data/Hora do Backup: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
Versao do Sistema: 1.0
Computador: $env:COMPUTERNAME
Usuario: $env:USERNAME

Conteudo do Backup:
-------------------
- Arquivo .env (sanitizado)
- Scripts Python
- Schema Supabase (SQL)
- Exportacao de dados (CSV)
- Logs recentes (ultimos 3)

Notas:
------
Para restaurar, extraia o arquivo ZIP e revise os CSVs.
Valores sensiveis no .env foram removidos por seguranca.

---
Backup gerado automaticamente pelo sistema FFGYM.
"@

Set-Content -Path $MetadataFile -Value $Metadata
Write-Log "Arquivo de metadados criado" "SUCCESS"

# 7. Compactar tudo em ZIP
Write-Log "Compactando backup..." "INFO"

$ZipPath = Join-Path $BackupDir "$BackupName.zip"

try {
    Compress-Archive -Path "$TempDir\*" -DestinationPath $ZipPath -Force
    $ZipSizeMB = [math]::Round((Get-Item $ZipPath).Length / 1MB, 2)
    Write-Log "Backup compactado: $ZipPath ($ZipSizeMB MB)" "SUCCESS"
} catch {
    Write-Log "Erro ao compactar backup: $($_.Exception.Message)" "ERROR"
}

# 8. Limpar diretorio temporario
Write-Log "Limpando arquivos temporarios..." "INFO"
Remove-Item -Path $TempDir -Recurse -Force -ErrorAction SilentlyContinue

# 9. Remover backups antigos (manter apenas ultimos N dias)
Write-Log "Removendo backups antigos (retencao: $RetentionDays dias)..." "INFO"

$OldBackups = Get-ChildItem -Path $BackupDir -Filter "backup_*.zip" -File |
              Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-$RetentionDays) }

if ($OldBackups.Count -gt 0) {
    foreach ($OldBackup in $OldBackups) {
        Remove-Item $OldBackup.FullName -Force
        Write-Log "Backup antigo removido: $($OldBackup.Name)" "INFO"
    }
} else {
    Write-Log "Nenhum backup antigo para remover" "INFO"
}

# 10. Resumo final
Write-Log "=== Backup Concluido ===" "SUCCESS"

$AllBackups = Get-ChildItem -Path $BackupDir -Filter "backup_*.zip" -File |
              Sort-Object LastWriteTime -Descending

$TotalSizeMB = [math]::Round(($AllBackups | Measure-Object -Property Length -Sum).Sum / 1MB, 2)

Write-Log "Total de backups: $($AllBackups.Count)" "INFO"
Write-Log "Espaco total usado: $TotalSizeMB MB" "INFO"
Write-Log "Backup mais recente: $($AllBackups[0].Name)" "INFO"

exit 0
