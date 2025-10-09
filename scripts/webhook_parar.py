#!/usr/bin/env python3
"""
Webhook para processar respostas "PARAR" do WhatsApp
Implementa opt-out LGPD-compliant
Pode ser usado com Flask/FastAPI ou como handler para n8n
"""

import sys
import re
from typing import Dict, Optional
from supabase import create_client, Client

from config import Config
from logger import criar_logger
from utils import normalizar_telefone

logger = criar_logger(__name__)


class ProcessadorOptOut:
    """Processa requisições de opt-out (PARAR)"""

    # Palavras-chave que acionam opt-out
    PALAVRAS_CHAVE_PARAR = [
        'parar',
        'pare',
        'stop',
        'cancelar',
        'descadastrar',
        'remover',
        'sair',
        'nao quero',
        'não quero'
    ]

    def __init__(self):
        self.config = Config
        self.supabase: Client = None

    def conectar_supabase(self) -> bool:
        """Conecta ao Supabase"""
        try:
            self.supabase = create_client(
                self.config.SUPABASE_URL,
                self.config.SUPABASE_SERVICE_ROLE
            )
            logger.info("Conectado ao Supabase")
            return True

        except Exception as e:
            logger.error(f"Erro ao conectar Supabase: {e}")
            return False

    def verificar_palavra_parar(self, mensagem: str) -> bool:
        """
        Verifica se mensagem contém palavra-chave de opt-out

        Args:
            mensagem: Texto da mensagem recebida

        Returns:
            True se contém palavra-chave, False caso contrário
        """
        if not mensagem:
            return False

        mensagem_lower = mensagem.lower().strip()

        for palavra in self.PALAVRAS_CHAVE_PARAR:
            if palavra in mensagem_lower:
                logger.info(f"Palavra-chave detectada: '{palavra}' em '{mensagem}'")
                return True

        return False

    def extrair_telefone_chat_id(self, chat_id: str) -> Optional[str]:
        """
        Extrai telefone de chat ID do WAHA

        Args:
            chat_id: Chat ID no formato 5565999999999@c.us

        Returns:
            Telefone normalizado (+5565999999999) ou None
        """
        # Remover sufixo @c.us
        numero = chat_id.replace('@c.us', '').replace('@g.us', '')

        # Adicionar +
        if numero.isdigit():
            return '+' + numero

        logger.warning(f"Chat ID inválido: {chat_id}")
        return None

    def buscar_lead_por_telefone(self, telefone: str) -> Optional[Dict]:
        """
        Busca lead pelo telefone

        Args:
            telefone: Telefone normalizado

        Returns:
            Dict com dados do lead ou None
        """
        try:
            response = self.supabase.table('leads')\
                .select('*')\
                .eq('telefone', telefone)\
                .execute()

            if response.data:
                return response.data[0]

            logger.warning(f"Lead não encontrado para telefone: {telefone}")
            return None

        except Exception as e:
            logger.error(f"Erro ao buscar lead: {e}")
            return None

    def processar_opt_out(self, telefone: str) -> bool:
        """
        Processa opt-out para um telefone

        Args:
            telefone: Telefone normalizado

        Returns:
            True se sucesso, False se erro
        """
        try:
            # Chamar função Supabase opt_out_lead
            response = self.supabase.rpc('opt_out_lead', {
                'telefone_param': telefone
            }).execute()

            logger.info(f"Opt-out processado para {telefone}")
            return True

        except Exception as e:
            # Se a função RPC não existir, fazer update direto
            logger.warning(f"Função opt_out_lead não encontrada, fazendo update direto")

            try:
                self.supabase.table('leads')\
                    .update({'opt_out': True})\
                    .eq('telefone', telefone)\
                    .execute()

                logger.info(f"Opt-out processado (update direto) para {telefone}")
                return True

            except Exception as e2:
                logger.error(f"Erro ao processar opt-out: {e2}")
                return False

    def registrar_log_opt_out(self, lead_id: str, mensagem: str) -> None:
        """Registra log de opt-out"""
        try:
            log_data = {
                'lead_id': lead_id,
                'mensagem': mensagem[:200],
                'status_envio': 'opt_out',
                'resposta': 'Usuário solicitou opt-out (PARAR)',
            }

            self.supabase.table('whatsapp_envios').insert(log_data).execute()
            logger.debug(f"Log de opt-out registrado para lead {lead_id}")

        except Exception as e:
            logger.warning(f"Erro ao registrar log de opt-out: {e}")

    def processar_mensagem_recebida(self, payload: Dict) -> Dict:
        """
        Processa mensagem recebida do webhook WAHA

        Args:
            payload: Payload do webhook contendo:
                - chatId: ID do chat (ex: 5565999999999@c.us)
                - text: Texto da mensagem
                - from: Remetente

        Returns:
            Dict com resultado: {'sucesso': bool, 'mensagem': str, 'acao': str}
        """
        chat_id = payload.get('chatId') or payload.get('from')
        mensagem = payload.get('text') or payload.get('body', '')

        if not chat_id or not mensagem:
            return {
                'sucesso': False,
                'mensagem': 'Payload inválido: faltam chatId ou text',
                'acao': 'nenhuma'
            }

        # Verificar se contém palavra-chave de parar
        if not self.verificar_palavra_parar(mensagem):
            return {
                'sucesso': True,
                'mensagem': 'Mensagem não contém palavra-chave de opt-out',
                'acao': 'ignorada'
            }

        # Extrair telefone
        telefone = self.extrair_telefone_chat_id(chat_id)
        if not telefone:
            return {
                'sucesso': False,
                'mensagem': 'Chat ID inválido',
                'acao': 'erro'
            }

        # Buscar lead
        lead = self.buscar_lead_por_telefone(telefone)
        if not lead:
            return {
                'sucesso': False,
                'mensagem': f'Lead não encontrado para telefone {telefone}',
                'acao': 'lead_nao_encontrado'
            }

        # Processar opt-out
        sucesso = self.processar_opt_out(telefone)

        if sucesso:
            # Registrar log
            self.registrar_log_opt_out(lead['id'], mensagem)

            return {
                'sucesso': True,
                'mensagem': f'Opt-out processado com sucesso para {lead["nome"]}',
                'acao': 'opt_out_realizado',
                'lead': lead
            }
        else:
            return {
                'sucesso': False,
                'mensagem': 'Erro ao processar opt-out',
                'acao': 'erro'
            }


# ==================== EXEMPLO DE USO COM FLASK ====================

def criar_app_flask():
    """Cria aplicação Flask para webhook"""
    try:
        from flask import Flask, request, jsonify
    except ImportError:
        print("Flask não instalado. Execute: pip install flask")
        sys.exit(1)

    app = Flask(__name__)
    processador = ProcessadorOptOut()
    processador.conectar_supabase()

    @app.route('/webhook/whatsapp', methods=['POST'])
    def webhook_whatsapp():
        """Endpoint para receber webhooks do WAHA"""
        try:
            payload = request.get_json()
            logger.info(f"Webhook recebido: {payload}")

            resultado = processador.processar_mensagem_recebida(payload)

            return jsonify(resultado), 200 if resultado['sucesso'] else 400

        except Exception as e:
            logger.error(f"Erro ao processar webhook: {e}")
            return jsonify({
                'sucesso': False,
                'mensagem': str(e)
            }), 500

    @app.route('/health', methods=['GET'])
    def health():
        """Health check"""
        return jsonify({'status': 'ok'}), 200

    return app


# ==================== EXEMPLO DE USO COM FASTAPI ====================

def criar_app_fastapi():
    """Cria aplicação FastAPI para webhook"""
    try:
        from fastapi import FastAPI, Request
        from fastapi.responses import JSONResponse
    except ImportError:
        print("FastAPI não instalado. Execute: pip install fastapi uvicorn")
        sys.exit(1)

    app = FastAPI(title="WhatsApp Opt-Out Webhook")
    processador = ProcessadorOptOut()
    processador.conectar_supabase()

    @app.post('/webhook/whatsapp')
    async def webhook_whatsapp(request: Request):
        """Endpoint para receber webhooks do WAHA"""
        try:
            payload = await request.json()
            logger.info(f"Webhook recebido: {payload}")

            resultado = processador.processar_mensagem_recebida(payload)

            status_code = 200 if resultado['sucesso'] else 400
            return JSONResponse(content=resultado, status_code=status_code)

        except Exception as e:
            logger.error(f"Erro ao processar webhook: {e}")
            return JSONResponse(
                content={'sucesso': False, 'mensagem': str(e)},
                status_code=500
            )

    @app.get('/health')
    async def health():
        """Health check"""
        return {'status': 'ok'}

    return app


# ==================== MODO STANDALONE (TESTE) ====================

def teste_standalone():
    """Modo de teste standalone"""
    print("=" * 80)
    print("TESTE DO PROCESSADOR DE OPT-OUT")
    print("=" * 80)

    processador = ProcessadorOptOut()

    if not processador.conectar_supabase():
        print("Erro ao conectar Supabase")
        return

    # Simular payload de webhook
    payload_exemplo = {
        'chatId': '5565999999999@c.us',
        'text': 'PARAR',
        'from': '5565999999999@c.us'
    }

    print(f"\nTestando com payload: {payload_exemplo}\n")

    resultado = processador.processar_mensagem_recebida(payload_exemplo)

    print("Resultado:")
    print(f"  Sucesso: {resultado['sucesso']}")
    print(f"  Mensagem: {resultado['mensagem']}")
    print(f"  Ação: {resultado['acao']}")

    if resultado.get('lead'):
        print(f"  Lead: {resultado['lead']['nome']}")


def main():
    """Ponto de entrada"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Webhook para processar opt-out (PARAR) do WhatsApp'
    )
    parser.add_argument(
        '--modo',
        choices=['flask', 'fastapi', 'teste'],
        default='teste',
        help='Modo de execução (padrão: teste)'
    )
    parser.add_argument(
        '--porta',
        type=int,
        default=5000,
        help='Porta para servidor web (padrão: 5000)'
    )

    args = parser.parse_args()

    if args.modo == 'teste':
        teste_standalone()

    elif args.modo == 'flask':
        app = criar_app_flask()
        print(f"\nIniciando servidor Flask na porta {args.porta}...")
        print(f"Webhook URL: http://localhost:{args.porta}/webhook/whatsapp")
        app.run(host='0.0.0.0', port=args.porta)

    elif args.modo == 'fastapi':
        import uvicorn
        app = criar_app_fastapi()
        print(f"\nIniciando servidor FastAPI na porta {args.porta}...")
        print(f"Webhook URL: http://localhost:{args.porta}/webhook/whatsapp")
        uvicorn.run(app, host='0.0.0.0', port=args.porta)


if __name__ == '__main__':
    main()
