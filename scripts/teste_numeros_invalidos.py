#!/usr/bin/env python3
"""
Teste de envio para numeros inexistentes/invalidos
Para verificar comportamento do sistema com falhas
"""

import os
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

WAHA_URL = os.getenv('WAHA_BASE_URL', 'https://lionalpha.up.railway.app')
WAHA_PATH = os.getenv('WAHA_SEND_TEXT_PATH', '/api/sendText')
WAHA_SESSION = os.getenv('WAHA_SESSION', 'default')
WAHA_API_KEY = os.getenv('WAHA_API_KEY')

# Numeros INVALIDOS para teste (nao existem)
NUMEROS_TESTE = [
    '5565999999999',  # Numero fake 1
    '5565888888888',  # Numero fake 2
    '5565777777777',  # Numero fake 3
]

MENSAGEM_TESTE = """TESTE SISTEMA - Numero Invalido

Esta e uma mensagem de teste enviada para um numero inexistente.

Objetivo: Verificar comportamento do sistema com numeros invalidos.

Timestamp: {timestamp}
"""


def enviar_para_numero(numero):
    """Envia mensagem para um numero"""
    chat_id = numero + '@c.us'

    mensagem = MENSAGEM_TESTE.format(
        timestamp=datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    )

    payload = {
        'chatId': chat_id,
        'text': mensagem,
        'session': WAHA_SESSION
    }

    url = f"{WAHA_URL}{WAHA_PATH}"
    headers = {'X-Api-Key': WAHA_API_KEY} if WAHA_API_KEY else {}

    print(f"\n>> Enviando para: {numero}")

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)

        print(f"   Status: {response.status_code}")

        if response.status_code == 201:
            print(f"   [OK] Mensagem aceita pela API")
            print(f"   Resposta: {response.json()}")
        else:
            print(f"   [AVISO] Status inesperado: {response.status_code}")
            print(f"   Resposta: {response.text}")

        return {
            'numero': numero,
            'status': response.status_code,
            'sucesso': response.status_code == 201,
            'resposta': response.text
        }

    except requests.exceptions.RequestException as e:
        print(f"   [ERRO] Falha na requisicao: {e}")
        return {
            'numero': numero,
            'status': 'erro',
            'sucesso': False,
            'erro': str(e)
        }


def main():
    print("="*60)
    print("   TESTE - ENVIO PARA NUMEROS INVALIDOS")
    print("="*60)
    print(f"\nURL WAHA: {WAHA_URL}")
    print(f"Session: {WAHA_SESSION}")
    print(f"\nNumeros a testar: {len(NUMEROS_TESTE)}")
    print("="*60)

    resultados = []

    for numero in NUMEROS_TESTE:
        resultado = enviar_para_numero(numero)
        resultados.append(resultado)

    # Resumo
    print("\n" + "="*60)
    print("   RESUMO DOS TESTES")
    print("="*60)

    for r in resultados:
        status_texto = "[OK]" if r['sucesso'] else "[FALHA]"
        print(f"{status_texto} {r['numero']} - Status: {r['status']}")

    print("\n" + "="*60)
    print("\nOBSERVACOES:")
    print("- API pode aceitar (201) mesmo para numeros invalidos")
    print("- WhatsApp pode rejeitar depois (mensagem nao entregue)")
    print("- Verificar no WhatsApp Web se mensagens aparecem como 'nao enviado'")
    print("="*60)


if __name__ == '__main__':
    main()
