#!/usr/bin/env python3
"""
Teste simples de conexao Supabase
"""

import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE')

print("Testando conexao Supabase...")
print(f"URL: {SUPABASE_URL}")
print(f"Key: {SUPABASE_KEY[:20]}... ({len(SUPABASE_KEY)} chars)")

try:
    from supabase import create_client, Client

    print("\nCriando cliente...")
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

    print("[OK] Cliente criado com sucesso!")

    print("\nTestando query na tabela leads...")
    response = supabase.table('leads').select('*').limit(1).execute()

    print(f"[OK] Query executada!")
    print(f"Total de registros encontrados: {len(response.data)}")

    if response.data:
        print(f"Exemplo de lead: {response.data[0]}")
    else:
        print("[AVISO] Nenhum lead encontrado no banco")
        print("        Execute: python processar_inativos.py")
        print("        Depois importe o SQL no Supabase")

except Exception as e:
    print(f"[ERRO] {e}")
    import traceback
    traceback.print_exc()
