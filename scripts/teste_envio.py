#!/usr/bin/env python3
"""
Script de teste para enviar mensagem WhatsApp via WAHA
Envia para um número específico para validar configuração
"""

import os
import sys
import requests
from datetime import datetime
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

WAHA_URL = os.getenv('WAHA_BASE_URL', 'https://lionalpha.up.railway.app')
WAHA_PATH = os.getenv('WAHA_SEND_TEXT_PATH', '/api/sendText')
WAHA_SESSION = os.getenv('WAHA_SESSION', 'default')
WAHA_API_KEY = os.getenv('WAHA_API_KEY')

# Número de teste
NUMERO_TESTE = '5566999301589'

# Mensagem de teste
MENSAGEM_TESTE = """TESTE - FFGYM WhatsApp System

Ola! Esta e uma mensagem de teste do sistema de reativacao.

Se voce recebeu esta mensagem, a integracao com WAHA esta funcionando corretamente!

Enviado em: {timestamp}
Session: {session}"""


def enviar_teste():
    """Envia mensagem de teste"""
    chat_id = NUMERO_TESTE + '@c.us'

    mensagem = MENSAGEM_TESTE.format(
        timestamp=datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
        session=WAHA_SESSION
    )

    payload = {
        'chatId': chat_id,
        'text': mensagem,
        'session': WAHA_SESSION
    }

    url = f"{WAHA_URL}{WAHA_PATH}"
    headers = {'X-Api-Key': WAHA_API_KEY} if WAHA_API_KEY else {}

    print(">> Enviando mensagem de teste...")
    print(f"   Numero: {NUMERO_TESTE}")
    print(f"   URL: {url}")
    print(f"   API Key configurada: {'Sim' if WAHA_API_KEY else 'Nao'}")
    print(f"   Session: {WAHA_SESSION}\n")

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()

        print("[OK] SUCESSO! Mensagem enviada.")
        print(f"     Status Code: {response.status_code}")
        print(f"     Resposta: {response.json()}")

    except requests.exceptions.RequestException as e:
        print(f"[ERRO] Falha ao enviar mensagem:")
        print(f"       {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"       Status: {e.response.status_code}")
            print(f"       Resposta: {e.response.text}")
        sys.exit(1)


if __name__ == '__main__':
    enviar_teste()
