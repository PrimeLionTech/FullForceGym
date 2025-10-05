#!/usr/bin/env python3
"""
Enviar mensagem de teste para o seu numero
Simula envio real do sistema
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

# SEU NUMERO PARA TESTE
MEU_NUMERO = '5566999301589'

# Mensagem igual ao sistema real
MENSAGEM_TEMPLATE = """Ola {nome}!

Notamos que voce esta inativo ha algum tempo. Estamos com novidades e gostariamos de reconecta-lo!

Para cancelar mensagens futuras, responda PARAR.

---
Voce autorizou o recebimento em {data_consentimento}."""


def criar_lead_teste():
    """Cria um lead de teste no banco com seu numero"""
    print(">> Criando lead de teste no banco...")

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

    lead_teste = {
        'nome': 'TESTE - Seu Nome',
        'telefone': '+' + MEU_NUMERO,
        'email': 'teste@email.com',
        'consentido': True,
        'data_consentimento': datetime.now().isoformat(),
        'origem_consentimento': 'teste_sistema',
        'whatsapp_ativado': False
    }

    # Deletar se já existir
    try:
        supabase.table('leads').delete().eq('telefone', '+' + MEU_NUMERO).execute()
    except:
        pass

    # Inserir
    response = supabase.table('leads').insert(lead_teste).execute()
    print(f"[OK] Lead criado: {response.data[0]['id']}")

    return response.data[0]


def enviar_mensagem(lead):
    """Envia mensagem WhatsApp"""
    chat_id = lead['telefone'].replace('+', '') + '@c.us'

    # Formatar data
    data_consent = lead.get('data_consentimento', 'data nao registrada')
    try:
        dt = datetime.fromisoformat(data_consent.replace('Z', '+00:00'))
        data_consent = dt.strftime('%d/%m/%Y %H:%M')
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
    print(f"   Para: {lead['nome']}")
    print(f"   Telefone: {lead['telefone']}")
    print(f"   Chat ID: {chat_id}")
    print(f"\n   Mensagem:")
    print("   " + "-"*50)
    for linha in mensagem.split('\n'):
        print(f"   {linha}")
    print("   " + "-"*50 + "\n")

    url = f"{WAHA_URL}{WAHA_PATH}"
    headers = {'X-Api-Key': WAHA_API_KEY} if WAHA_API_KEY else {}

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code == 201:
            print("[OK] MENSAGEM ENVIADA COM SUCESSO!")
            print(f"     Status: {response.status_code}")
            print(f"     ID da mensagem: {response.json().get('id', {}).get('id', 'N/A')}")
            return True
        else:
            print(f"[ERRO] Falha ao enviar")
            print(f"       Status: {response.status_code}")
            print(f"       Resposta: {response.text[:200]}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"[ERRO] Excecao: {e}")
        return False


def registrar_log(supabase, lead, sucesso):
    """Registra log no banco"""
    print("\n>> Registrando log de envio...")

    log_data = {
        'lead_id': lead['id'],
        'mensagem': MENSAGEM_TEMPLATE.format(nome=lead['nome'], data_consentimento='...'),
        'status_envio': 'sucesso' if sucesso else 'falha',
        'resposta': 'Enviado com sucesso' if sucesso else 'Falha no envio'
    }

    try:
        supabase.table('whatsapp_envios').insert(log_data).execute()
        print("[OK] Log registrado na tabela whatsapp_envios")
    except Exception as e:
        print(f"[AVISO] Erro ao registrar log: {e}")


def marcar_ativado(supabase, lead_id):
    """Marca lead como ativado"""
    print("\n>> Marcando lead como ativado...")

    try:
        supabase.table('leads').update({
            'whatsapp_ativado': True
        }).eq('id', lead_id).execute()
        print("[OK] Lead marcado como whatsapp_ativado = true")
    except Exception as e:
        print(f"[AVISO] Erro ao marcar: {e}")


def main():
    print("="*60)
    print("   TESTE DE ENVIO - PARA SEU PROPRIO NUMERO")
    print("="*60)
    print(f"\n   Numero de destino: {MEU_NUMERO}")
    print(f"   Timestamp: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("\n" + "="*60 + "\n")

    # 1. Criar lead de teste
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    lead = criar_lead_teste()

    # 2. Enviar mensagem
    sucesso = enviar_mensagem(lead)

    # 3. Registrar log
    registrar_log(supabase, lead, sucesso)

    # 4. Marcar como ativado se sucesso
    if sucesso:
        marcar_ativado(supabase, lead['id'])

    # 5. Resumo
    print("\n" + "="*60)
    if sucesso:
        print("   [SUCESSO] Verifique seu WhatsApp!")
        print("")
        print("   Voce deve ter recebido:")
        print("   - Uma mensagem personalizada")
        print("   - Com seu nome")
        print("   - Data e hora do consentimento")
        print("   - Opcao de responder PARAR")
    else:
        print("   [FALHA] Mensagem nao foi enviada")
        print("   Verifique os logs acima para detalhes")
    print("="*60)


if __name__ == '__main__':
    main()
