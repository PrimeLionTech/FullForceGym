#!/usr/bin/env python3
"""
Teste de envio para numeros falsos/inexistentes
Para verificar comportamento do sistema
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

# Numeros FALSOS para teste
NUMEROS_FAKE = [
    '5566999999999',
    '5566666666666',
    '5565888888888',
]

MENSAGEM_TEMPLATE = """Ola {nome}!

Notamos que voce esta inativo ha algum tempo. Estamos com novidades e gostariamos de reconecta-lo!

Para cancelar mensagens futuras, responda PARAR.

---
Voce autorizou o recebimento em {data_consentimento}."""


def criar_leads_fake():
    """Cria leads fake no banco"""
    print(">> Criando leads fake no banco...\n")

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    leads_criados = []

    for i, numero in enumerate(NUMEROS_FAKE, 1):
        # Limpar se já existe
        try:
            supabase.table('leads').delete().eq('telefone', '+' + numero).execute()
        except:
            pass

        lead = {
            'nome': f'TESTE FAKE {i}',
            'telefone': '+' + numero,
            'email': f'fake{i}@teste.com',
            'consentido': True,
            'data_consentimento': datetime.now().isoformat(),
            'origem_consentimento': 'teste_numeros_fake',
            'whatsapp_ativado': False
        }

        response = supabase.table('leads').insert(lead).execute()
        lead_criado = response.data[0]
        leads_criados.append(lead_criado)
        print(f"[OK] Lead {i} criado: {lead_criado['nome']} - {lead_criado['telefone']}")

    return leads_criados


def enviar_mensagem(lead):
    """Tenta enviar mensagem WhatsApp"""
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

    print(f"\n>> Enviando para: {lead['nome']}")
    print(f"   Telefone: {lead['telefone']}")
    print(f"   Chat ID: {chat_id}")

    url = f"{WAHA_URL}{WAHA_PATH}"
    headers = {'X-Api-Key': WAHA_API_KEY} if WAHA_API_KEY else {}

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code == 201:
            print(f"   [OK] Status 201 - API aceitou")
            return {'sucesso': True, 'status': 201, 'resposta': 'API aceitou'}
        else:
            print(f"   [ERRO] Status {response.status_code}")
            erro = response.json().get('exception', {}).get('message', 'Erro desconhecido')
            print(f"   [INFO] Motivo: {erro}")
            return {'sucesso': False, 'status': response.status_code, 'erro': erro}

    except requests.exceptions.RequestException as e:
        print(f"   [ERRO] Excecao: {e}")
        return {'sucesso': False, 'status': 'excecao', 'erro': str(e)}


def registrar_log(supabase, lead, resultado):
    """Registra log no banco"""
    log_data = {
        'lead_id': lead['id'],
        'mensagem': MENSAGEM_TEMPLATE.format(nome=lead['nome'], data_consentimento='...'),
        'status_envio': 'sucesso' if resultado['sucesso'] else 'falha',
        'resposta': str(resultado.get('resposta', resultado.get('erro', ''))),
        'codigo_erro': resultado.get('erro', None)
    }

    try:
        supabase.table('whatsapp_envios').insert(log_data).execute()
        print(f"   [LOG] Registrado no banco")
    except Exception as e:
        print(f"   [AVISO] Erro ao registrar log: {e}")


def marcar_ativado(supabase, lead_id, sucesso):
    """Marca lead como ativado apenas se sucesso"""
    if sucesso:
        try:
            supabase.table('leads').update({
                'whatsapp_ativado': True
            }).eq('id', lead_id).execute()
            print(f"   [OK] Marcado como ativado")
        except Exception as e:
            print(f"   [AVISO] Erro ao marcar: {e}")
    else:
        print(f"   [INFO] NAO marcado como ativado (falha no envio)")


def main():
    print("="*60)
    print("   TESTE DE ENVIO - NUMEROS FALSOS/INEXISTENTES")
    print("="*60)
    print(f"\n   Objetivo: Ver comportamento com numeros invalidos")
    print(f"   Timestamp: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("\n" + "="*60 + "\n")

    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    # 1. Criar leads fake
    leads = criar_leads_fake()

    # 2. Tentar enviar para cada um
    print("\n" + "="*60)
    print("   TENTANDO ENVIAR MENSAGENS")
    print("="*60)

    resultados = []

    for lead in leads:
        resultado = enviar_mensagem(lead)
        registrar_log(supabase, lead, resultado)
        marcar_ativado(supabase, lead['id'], resultado['sucesso'])
        resultados.append({'lead': lead, 'resultado': resultado})

    # 3. Resumo final
    print("\n" + "="*60)
    print("   RESUMO DOS TESTES")
    print("="*60)

    sucesso_count = sum(1 for r in resultados if r['resultado']['sucesso'])
    erro_count = sum(1 for r in resultados if not r['resultado']['sucesso'])

    print(f"\nTotal testado: {len(resultados)}")
    print(f"Sucessos: {sucesso_count}")
    print(f"Erros: {erro_count}")

    print("\nDetalhamento:")
    for r in resultados:
        status = "[OK]" if r['resultado']['sucesso'] else "[ERRO]"
        nome = r['lead']['nome']
        telefone = r['lead']['telefone']
        erro = r['resultado'].get('erro', 'N/A')[:50]
        print(f"  {status} {nome} ({telefone})")
        if not r['resultado']['sucesso']:
            print(f"       Motivo: {erro}")

    print("\n" + "="*60)
    print("\nOBSERVACOES:")
    print("- Numeros fake normalmente retornam erro 500")
    print("- Erro comum: 'No LID for user' (numero nao existe no WhatsApp)")
    print("- Sistema registra tudo no banco (sucesso ou falha)")
    print("- Apenas sucessos sao marcados como whatsapp_ativado=true")
    print("="*60)


if __name__ == '__main__':
    main()
