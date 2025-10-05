#!/usr/bin/env python3
"""
Script de validação completa do sistema WhatsApp
Verifica todos os componentes e configurações
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Cores para output (se terminal suportar)
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'
CHECK = '[OK]'
CROSS = '[ERRO]'
WARN = '[AVISO]'


def print_status(ok, message):
    """Imprime status colorido"""
    if ok:
        print(f"{GREEN}{CHECK}{RESET} {message}")
    else:
        print(f"{RED}{CROSS}{RESET} {message}")
    return ok


def print_warning(message):
    """Imprime aviso"""
    print(f"{YELLOW}{WARN}{RESET} {message}")


def validar_env():
    """Valida variáveis de ambiente"""
    print("\n=== 1. VALIDACAO DE VARIAVEIS DE AMBIENTE ===\n")

    load_dotenv()

    checks = []

    # SUPABASE_URL
    supabase_url = os.getenv('SUPABASE_URL')
    checks.append(print_status(
        supabase_url and 'supabase.co' in supabase_url,
        f"SUPABASE_URL: {supabase_url or 'NAO CONFIGURADO'}"
    ))

    # SUPABASE_SERVICE_ROLE
    supabase_key = os.getenv('SUPABASE_SERVICE_ROLE')
    key_ok = supabase_key and len(supabase_key) > 100 and 'ey' in supabase_key
    checks.append(print_status(
        key_ok,
        f"SUPABASE_SERVICE_ROLE: {'Configurada (' + str(len(supabase_key or '')) + ' chars)' if supabase_key else 'NAO CONFIGURADA'}"
    ))

    if not key_ok:
        print_warning("   Obter em: https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/settings/api")
        print_warning("   Copiar: service_role (secret) key")

    # WAHA_BASE_URL
    waha_url = os.getenv('WAHA_BASE_URL')
    checks.append(print_status(
        waha_url and 'railway.app' in waha_url,
        f"WAHA_BASE_URL: {waha_url or 'NAO CONFIGURADO'}"
    ))

    # WAHA_API_KEY
    waha_key = os.getenv('WAHA_API_KEY')
    checks.append(print_status(
        waha_key and len(waha_key) > 30,
        f"WAHA_API_KEY: {'Configurada (' + str(len(waha_key or '')) + ' chars)' if waha_key else 'NAO CONFIGURADA'}"
    ))

    # LIMITE_DIARIO
    limite = os.getenv('LIMITE_DIARIO')
    checks.append(print_status(
        limite and limite.isdigit(),
        f"LIMITE_DIARIO: {limite or 'NAO CONFIGURADO'}"
    ))

    return all(checks)


def validar_waha():
    """Valida conexão com WAHA"""
    print("\n=== 2. VALIDACAO WAHA (WhatsApp API) ===\n")

    load_dotenv()
    waha_url = os.getenv('WAHA_BASE_URL')
    waha_key = os.getenv('WAHA_API_KEY')

    if not waha_url:
        print_status(False, "WAHA_BASE_URL nao configurada")
        return False

    checks = []

    # Health check
    try:
        response = requests.get(f"{waha_url}/health", timeout=10)
        checks.append(print_status(
            response.status_code == 200,
            f"Health endpoint: {response.status_code}"
        ))
    except requests.exceptions.RequestException as e:
        checks.append(print_status(False, f"Health endpoint: ERRO - {e}"))

    # Sessions check
    try:
        headers = {'X-Api-Key': waha_key} if waha_key else {}
        response = requests.get(f"{waha_url}/api/sessions", headers=headers, timeout=10)

        if response.status_code == 200:
            sessions = response.json()
            if sessions:
                session_status = sessions[0].get('status', 'UNKNOWN') if isinstance(sessions, list) else 'UNKNOWN'
                checks.append(print_status(
                    session_status in ['WORKING', 'CONNECTED'],
                    f"WhatsApp session status: {session_status}"
                ))

                if session_status not in ['WORKING', 'CONNECTED']:
                    print_warning("   Escanear QR Code em: Railway Dashboard > View Logs")
            else:
                checks.append(print_status(False, "Nenhuma sessao encontrada"))
        else:
            checks.append(print_status(False, f"Sessions endpoint: {response.status_code}"))
    except requests.exceptions.RequestException as e:
        checks.append(print_status(False, f"Sessions endpoint: ERRO - {e}"))

    return all(checks)


def validar_supabase():
    """Valida conexão com Supabase"""
    print("\n=== 3. VALIDACAO SUPABASE (Banco de Dados) ===\n")

    load_dotenv()

    try:
        from supabase import create_client
    except ImportError:
        print_status(False, "Biblioteca supabase nao instalada")
        print_warning("   Executar: pip install supabase")
        return False

    supabase_url = os.getenv('SUPABASE_URL')
    supabase_key = os.getenv('SUPABASE_SERVICE_ROLE')

    if not supabase_url or not supabase_key:
        print_status(False, "Credenciais Supabase nao configuradas")
        return False

    checks = []

    try:
        client = create_client(supabase_url, supabase_key)

        # Testar conexão
        try:
            result = client.table('leads').select('id').limit(1).execute()
            checks.append(print_status(True, "Conexao com Supabase: OK"))

            # Contar leads
            count_result = client.table('leads').select('id', count='exact').execute()
            total_leads = count_result.count if hasattr(count_result, 'count') else 0
            checks.append(print_status(True, f"Total de leads no banco: {total_leads}"))

            if total_leads == 0:
                print_warning("   Nenhum lead importado. Executar: python processar_inativos.py")

            # Verificar view leads_para_ativar
            try:
                ativar_result = client.table('leads_para_ativar').select('*').execute()
                total_ativar = len(ativar_result.data) if ativar_result.data else 0
                checks.append(print_status(True, f"Leads prontos para ativar: {total_ativar}"))

                if total_ativar == 0 and total_leads > 0:
                    print_warning("   Todos os leads ja foram ativados ou nao tem consentimento")
            except Exception as e:
                checks.append(print_status(False, f"View leads_para_ativar: ERRO - {e}"))
                print_warning("   Executar schema.sql no Supabase SQL Editor")

        except Exception as e:
            checks.append(print_status(False, f"Tabela 'leads' nao encontrada: {e}"))
            print_warning("   Executar schema.sql no Supabase SQL Editor")
            print_warning("   URL: https://supabase.com/dashboard/project/oprrsfeljeyuebqarhjn/sql/new")

    except Exception as e:
        checks.append(print_status(False, f"Erro ao conectar Supabase: {e}"))

    return all(checks)


def validar_python_deps():
    """Valida dependências Python"""
    print("\n=== 4. VALIDACAO DEPENDENCIAS PYTHON ===\n")

    deps = [
        'supabase',
        'requests',
        'dotenv',
        'openpyxl',
        'pandas'
    ]

    checks = []

    for dep in deps:
        try:
            if dep == 'dotenv':
                __import__('dotenv')
            else:
                __import__(dep)
            checks.append(print_status(True, f"Biblioteca {dep}: Instalada"))
        except ImportError:
            checks.append(print_status(False, f"Biblioteca {dep}: NAO INSTALADA"))

    if not all(checks):
        print_warning("\n   Instalar dependencias: pip install -r requirements.txt")

    return all(checks)


def validar_arquivos():
    """Valida arquivos essenciais"""
    print("\n=== 5. VALIDACAO ARQUIVOS ESSENCIAIS ===\n")

    arquivos = [
        'requirements.txt',
        'processar_inativos.py',
        'enviar_diario.py',
        'teste_envio.py',
        '.env'
    ]

    checks = []

    for arquivo in arquivos:
        exists = os.path.exists(arquivo)
        checks.append(print_status(exists, f"{arquivo}: {'Encontrado' if exists else 'NAO ENCONTRADO'}"))

    return all(checks)


def main():
    """Execução principal"""
    print("\n" + "="*60)
    print("   VALIDACAO COMPLETA DO SISTEMA WHATSAPP")
    print("="*60)

    resultados = []

    # Executar validações
    resultados.append(('Variaveis de Ambiente', validar_env()))
    resultados.append(('Dependencias Python', validar_python_deps()))
    resultados.append(('Arquivos Essenciais', validar_arquivos()))
    resultados.append(('WAHA (WhatsApp API)', validar_waha()))
    resultados.append(('Supabase (Banco)', validar_supabase()))

    # Resumo final
    print("\n" + "="*60)
    print("   RESUMO DA VALIDACAO")
    print("="*60 + "\n")

    total_ok = sum(1 for _, ok in resultados if ok)
    total = len(resultados)

    for nome, ok in resultados:
        print_status(ok, nome)

    print("\n" + "="*60)
    if total_ok == total:
        print(f"{GREEN}   SISTEMA PRONTO PARA USO! ({total_ok}/{total}){RESET}")
        print("="*60)
        print("\nProximos passos:")
        print("  1. python processar_inativos.py  (se ainda nao importou leads)")
        print("  2. python teste_envio.py         (testar envio individual)")
        print("  3. python enviar_diario.py       (enviar em lote)")
    else:
        print(f"{RED}   SISTEMA COM PENDENCIAS ({total_ok}/{total}){RESET}")
        print("="*60)
        print("\nCorrigir os erros acima antes de usar o sistema.")
        print("Consultar: SISTEMA_WHATSAPP_COMPLETO.md")
        sys.exit(1)


if __name__ == '__main__':
    main()
