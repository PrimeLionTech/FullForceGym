#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para conectar novo WhatsApp no WAHA
Gera QR Code para escaneamento
"""

import os
import requests
from dotenv import load_dotenv
import time

load_dotenv()

WAHA_BASE_URL = os.getenv('WAHA_BASE_URL', 'https://lionalpha.up.railway.app')
SESSION_NAME = os.getenv('WAHA_SESSION', 'default')

def criar_sessao():
    """Cria nova sessão WAHA"""
    url = f"{WAHA_BASE_URL}/api/sessions"

    payload = {
        "name": SESSION_NAME,
        "config": {
            "proxy": None,
            "noweb": {
                "store": {
                    "enabled": True,
                    "fullSync": False
                }
            }
        }
    }

    try:
        response = requests.post(url, json=payload, timeout=30)
        print(f"[INFO] Criando sessao '{SESSION_NAME}'...")
        print(f"Status: {response.status_code}")

        if response.status_code in [200, 201]:
            print("[OK] Sessao criada com sucesso!")
            return True
        else:
            print(f"[AVISO] Response: {response.text}")
            return True  # Pode já existir

    except Exception as e:
        print(f"[ERRO] Erro ao criar sessao: {e}")
        return False

def obter_qr_code():
    """Obtém QR Code da sessão"""
    url = f"{WAHA_BASE_URL}/api/{SESSION_NAME}/auth/qr"

    try:
        response = requests.get(url, timeout=30)

        if response.status_code == 200:
            data = response.json()
            if 'qr' in data:
                print("\n" + "="*60)
                print("QR CODE DISPONIVEL!")
                print("="*60)
                print(data['qr'])
                print("="*60)
                print("\nEscaneie este QR Code com WhatsApp:")
                print("1. Abra WhatsApp")
                print("2. Toque em 'Aparelhos Conectados'")
                print("3. Toque em 'Conectar um aparelho'")
                print("4. Escaneie o codigo acima")
                return True
            else:
                print("[INFO] QR Code ainda nao disponivel")
                return False
        else:
            print(f"[INFO] Aguardando QR Code... (Status: {response.status_code})")
            return False

    except Exception as e:
        print(f"[AVISO] Erro ao obter QR: {e}")
        return False

def verificar_status():
    """Verifica status da conexão"""
    url = f"{WAHA_BASE_URL}/api/sessions"

    try:
        response = requests.get(url, timeout=10)
        sessions = response.json()

        if sessions:
            for session in sessions:
                if session['name'] == SESSION_NAME:
                    status = session.get('status', 'UNKNOWN')
                    print(f"\n[STATUS] Sessao: {status}")

                    if status == 'WORKING':
                        me = session.get('me', {})
                        print(f"[OK] Conectado como: {me.get('pushName', 'N/A')}")
                        print(f"[OK] Numero: {me.get('id', 'N/A')}")
                        return True
                    return False
        else:
            print("[INFO] Nenhuma sessao ativa")
            return False

    except Exception as e:
        print(f"[ERRO] Erro ao verificar status: {e}")
        return False

def main():
    print("="*60)
    print("CONECTAR WHATSAPP DA CLIENTE NO WAHA")
    print("="*60)

    # 1. Verificar se já existe sessão ativa
    print("\n[1/4] Verificando sessao existente...")
    if verificar_status():
        print("[AVISO] Ja existe uma sessao conectada!")
        resposta = input("Deseja desconectar e criar nova? (s/N): ").lower()
        if resposta != 's':
            print("Operacao cancelada.")
            return

        # Desconectar
        print("\n[INFO] Desconectando sessao atual...")
        try:
            requests.delete(f"{WAHA_BASE_URL}/api/sessions/{SESSION_NAME}", timeout=30)
            time.sleep(2)
            print("[OK] Sessao desconectada")
        except Exception as e:
            print(f"[ERRO] Erro ao desconectar: {e}")

    # 2. Criar nova sessão
    print("\n[2/4] Criando nova sessao...")
    if not criar_sessao():
        print("[ERRO] Falha ao criar sessao")
        return

    time.sleep(3)

    # 3. Aguardar e obter QR Code
    print("\n[3/4] Aguardando QR Code...")
    print("[INFO] Isso pode levar ate 30 segundos...")

    tentativas = 0
    max_tentativas = 15

    while tentativas < max_tentativas:
        tentativas += 1
        print(f"Tentativa {tentativas}/{max_tentativas}...", end='\r')

        if obter_qr_code():
            break

        time.sleep(2)

    if tentativas >= max_tentativas:
        print("\n[ERRO] QR Code nao apareceu")
        print("\nSOLUCAO ALTERNATIVA:")
        print("1. Acesse: https://railway.app")
        print("2. Abra seu projeto WAHA")
        print("3. Va em 'Logs'")
        print("4. O QR Code aparecera la")
        return

    # 4. Aguardar escaneamento
    print("\n[4/4] Aguardando escaneamento...")
    print("[INFO] Escaneie o QR Code acima com WhatsApp da cliente")

    tentativas = 0
    max_tentativas = 30

    while tentativas < max_tentativas:
        tentativas += 1
        time.sleep(2)

        if verificar_status():
            print("\n" + "="*60)
            print("SUCESSO! WhatsApp conectado!")
            print("="*60)
            return

    print("\n[TIMEOUT] Escaneamento nao detectado em 60 segundos")
    print("Execute o script novamente quando estiver pronto")

if __name__ == '__main__':
    main()
