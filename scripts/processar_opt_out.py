#!/usr/bin/env python3
"""
Script para processar opt-outs recebidos via WhatsApp
Monitora mensagens com palavras-chave: PARAR, CANCELAR, SAIR, STOP
Anonimiza dados automaticamente conforme LGPD Art. 18, VI
"""

import os
import sys
import re
from datetime import datetime
from typing import List, Dict
import requests
from supabase import create_client, Client
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE')
WAHA_URL = os.getenv('WAHA_BASE_URL')
WAHA_API_KEY = os.getenv('WAHA_API_KEY')
WAHA_SESSION = os.getenv('WAHA_SESSION', 'default')

# Palavras-chave de opt-out (case insensitive)
OPT_OUT_KEYWORDS = [
    'PARAR', 'STOP', 'CANCELAR', 'SAIR', 'REMOVER',
    'NAO QUERO', 'DESCADASTRAR', 'DESINSCREVER'
]

# Mensagem de confirmação
MENSAGEM_CONFIRMACAO = """Entendido! Você foi removido da nossa lista.

Seus dados serão anonimizados imediatamente e completamente deletados em até 30 dias.

Caso queira retomar contato no futuro, entre em contato através de nossos canais oficiais.

Obrigado!"""


def validar_ambiente():
    """Valida variáveis de ambiente"""
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("[ERRO] Configure SUPABASE_URL e SUPABASE_SERVICE_ROLE no .env")
        sys.exit(1)
    if not WAHA_URL:
        print("[ERRO] Configure WAHA_BASE_URL no .env")
        sys.exit(1)
    print("[OK] Variáveis de ambiente validadas")


def buscar_mensagens_nao_lidas(supabase: Client) -> List[Dict]:
    """
    Busca mensagens recebidas no WAHA que ainda não foram processadas
    NOTA: Requer webhook configurado ou polling manual
    """
    # IMPLEMENTAÇÃO DEPENDE DE WEBHOOK WAHA
    # Por enquanto, retorna lista vazia
    # Em produção, implementar:
    # 1. Webhook WAHA -> Supabase (via n8n ou API Gateway)
    # 2. Tabela 'mensagens_recebidas' no Supabase
    # 3. Query: SELECT * FROM mensagens_recebidas WHERE processada = false

    print("[INFO] Implementar webhook WAHA para captura de mensagens")
    return []


def extrair_telefone_chat_id(chat_id: str) -> str:
    """
    Converte chat_id do WAHA para formato E.164
    Input: 5565999999999@c.us
    Output: +5565999999999
    """
    telefone = chat_id.replace('@c.us', '').replace('@g.us', '')
    if not telefone.startswith('+'):
        telefone = '+' + telefone
    return telefone


def detectar_opt_out(mensagem: str) -> bool:
    """Detecta se mensagem contém palavra-chave de opt-out"""
    mensagem_upper = mensagem.upper().strip()

    for keyword in OPT_OUT_KEYWORDS:
        if re.search(r'\b' + keyword + r'\b', mensagem_upper):
            print(f"[DETECTADO] Palavra-chave: {keyword}")
            return True

    return False


def processar_opt_out(supabase: Client, telefone: str) -> bool:
    """
    Marca lead como opt-out e anonimiza dados
    Utiliza função opt_out_lead() do banco (que agora anonimiza via trigger)
    """
    try:
        # Buscar lead pelo telefone
        response = supabase.table('leads').select('id, nome, opt_out').eq('telefone', telefone).execute()

        if not response.data:
            print(f"[AVISO] Lead não encontrado: {telefone}")
            return False

        lead = response.data[0]

        if lead.get('opt_out'):
            print(f"[INFO] Lead já estava em opt-out: {lead.get('nome')}")
            return True

        # Marcar como opt-out (trigger anonimiza automaticamente)
        supabase.table('leads').update({
            'opt_out': True,
            'data_opt_out': datetime.now().isoformat()
        }).eq('id', lead['id']).execute()

        print(f"[OK] Opt-out processado e dados anonimizados: {lead.get('nome')} ({telefone})")

        # Registrar auditoria manual (adicional ao trigger)
        supabase.table('lgpd_audit_log').insert({
            'tabela': 'leads',
            'operacao': 'OPT_OUT_WHATSAPP',
            'lead_id': lead['id'],
            'usuario': 'processar_opt_out.py',
            'motivo': 'Usuário respondeu PARAR via WhatsApp',
            'dados_acessados': {'telefone': telefone, 'metodo': 'whatsapp_resposta'}
        }).execute()

        return True

    except Exception as e:
        print(f"[ERRO] Falha ao processar opt-out: {e}")
        return False


def enviar_confirmacao(telefone: str, chat_id: str):
    """Envia mensagem de confirmação de opt-out"""
    payload = {
        'chatId': chat_id,
        'text': MENSAGEM_CONFIRMACAO,
        'session': WAHA_SESSION
    }

    try:
        url = f"{WAHA_URL}/api/sendText"
        headers = {'X-Api-Key': WAHA_API_KEY} if WAHA_API_KEY else {}
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()

        print(f"[OK] Confirmação enviada para {telefone}")
        return True

    except requests.exceptions.RequestException as e:
        print(f"[ERRO] Falha ao enviar confirmação: {e}")
        return False


def processar_mensagens_webhook(mensagens: List[Dict]):
    """
    Processa mensagens recebidas via webhook
    Formato esperado:
    {
        'chatId': '5565999999999@c.us',
        'body': 'PARAR',
        'timestamp': 1234567890
    }
    """
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    processadas = 0

    for msg in mensagens:
        chat_id = msg.get('chatId', '')
        texto = msg.get('body', '')

        print(f"\n>> Processando mensagem de {chat_id}")

        if detectar_opt_out(texto):
            telefone = extrair_telefone_chat_id(chat_id)

            # Processar opt-out
            if processar_opt_out(supabase, telefone):
                # Enviar confirmação
                enviar_confirmacao(telefone, chat_id)
                processadas += 1

    return processadas


def main():
    """Fluxo principal"""
    print("=" * 60)
    print("   PROCESSADOR DE OPT-OUT VIA WHATSAPP")
    print("=" * 60)
    print(f"   Timestamp: {datetime.now().isoformat()}\n")

    # Validar ambiente
    validar_ambiente()

    # Conectar Supabase
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("[OK] Conectado ao Supabase\n")

    # Buscar mensagens (implementar webhook)
    mensagens = buscar_mensagens_nao_lidas(supabase)

    if not mensagens:
        print("[INFO] Nenhuma mensagem nova para processar")
        print("\n[IMPORTANTE] Implementar webhook WAHA:")
        print("  1. Configurar webhook no WAHA: POST /api/webhooks")
        print("  2. Apontar para endpoint: https://seu-servidor.com/webhook/waha")
        print("  3. Endpoint deve chamar este script ou função processar_mensagens_webhook()")
        return

    # Processar mensagens
    processadas = processar_mensagens_webhook(mensagens)

    print("\n" + "=" * 60)
    print(f"[OK] Processamento concluído")
    print(f"     Mensagens processadas: {processadas}")
    print("=" * 60)


def processar_manual(telefone: str):
    """
    Função auxiliar para processar opt-out manualmente
    Uso: python processar_opt_out.py manual +5565999999999
    """
    validar_ambiente()
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    print(f"\n>> Processando opt-out manual para: {telefone}")

    if processar_opt_out(supabase, telefone):
        # Enviar confirmação
        chat_id = telefone.replace('+', '') + '@c.us'
        enviar_confirmacao(telefone, chat_id)
        print("\n[OK] Opt-out processado com sucesso!")
    else:
        print("\n[ERRO] Falha ao processar opt-out")


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'manual':
        if len(sys.argv) < 3:
            print("Uso: python processar_opt_out.py manual +5565999999999")
            sys.exit(1)
        processar_manual(sys.argv[2])
    else:
        main()
