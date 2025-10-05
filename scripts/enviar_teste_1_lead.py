#!/usr/bin/env python3
"""
Teste de envio para apenas 1 lead
"""

import os
import sys
from datetime import datetime
import requests
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE')
WAHA_URL = os.getenv('WAHA_BASE_URL')
WAHA_PATH = os.getenv('WAHA_SEND_TEXT_PATH', '/api/sendText')
WAHA_SESSION = os.getenv('WAHA_SESSION', 'default')
WAHA_API_KEY = os.getenv('WAHA_API_KEY')

MENSAGEM_TEMPLATE = """Ola {nome}!

Notamos que voce esta inativo ha algum tempo. Estamos com novidades e gostariamos de reconecta-lo!

Para cancelar mensagens futuras, responda PARAR.

---
Voce autorizou o recebimento em {data_consentimento}."""


def main():
    print(">> Teste de envio para 1 lead")

    # Conectar Supabase
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("[OK] Conectado ao Supabase")

    # Buscar 1 lead
    response = supabase.table('leads_para_ativar').select('*').limit(1).execute()

    if not response.data:
        print("[ERRO] Nenhum lead encontrado")
        sys.exit(1)

    lead = response.data[0]
    print(f"\n>> Lead: {lead['nome']}")
    print(f"   Telefone: {lead['telefone']}")

    # Preparar mensagem
    chat_id = lead['telefone'].replace('+', '') + '@c.us'

    data_consent = lead.get('data_consentimento', 'nao registrada')
    if data_consent:
        try:
            dt = datetime.fromisoformat(data_consent.replace('Z', '+00:00'))
            data_consent = dt.strftime('%d/%m/%Y')
        except:
            pass

    mensagem = MENSAGEM_TEMPLATE.format(
        nome=lead['nome'],
        data_consentimento=data_consent
    )

    payload = {
        'chatId': chat_id,
        'text': mensagem,
        'session': WAHA_SESSION
    }

    print(f"\n>> Enviando mensagem...")
    print(f"   Chat ID: {chat_id}")
    print(f"   Mensagem:\n{mensagem}\n")

    # Enviar
    url = f"{WAHA_URL}{WAHA_PATH}"
    headers = {'X-Api-Key': WAHA_API_KEY} if WAHA_API_KEY else {}

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        print(f"   Status: {response.status_code}")

        if response.status_code == 201:
            print("[OK] Mensagem enviada com sucesso!")
            print(f"     Resposta: {response.json()}")
        else:
            print(f"[ERRO] Falha ao enviar")
            print(f"       Resposta: {response.text}")

    except requests.exceptions.RequestException as e:
        print(f"[ERRO] {e}")


if __name__ == '__main__':
    main()
