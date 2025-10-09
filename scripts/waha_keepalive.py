#!/usr/bin/env python3
"""
WAHA Keep-Alive Service - Sistema de Monitoramento 24/7
Mantém o WAHA ativo no Railway com health checks e reconexão automática
"""

import os
import sys
import requests
import time
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Adicionar diretório scripts ao path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from logger import setup_logger
    logger = setup_logger('waha_keepalive')
except ImportError:
    import logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('waha_keepalive.log'),
            logging.StreamHandler()
        ]
    )
    logger = logging.getLogger(__name__)

# Carregar variáveis de ambiente
env_path = Path(__file__).parent / '.env'
load_dotenv(env_path)

# Configurações
WAHA_BASE_URL = os.getenv('WAHA_BASE_URL', 'https://lionalpha.up.railway.app')
WAHA_API_KEY = os.getenv('WAHA_API_KEY', '440fa5b14e78d74c819c4e0ae40abdfa59330216b323ef5c566a14d4013c5fa9')
WAHA_SESSION = os.getenv('WAHA_SESSION', 'default')
CHECK_INTERVAL = int(os.getenv('KEEPALIVE_INTERVAL', '300'))  # 5 minutos
N8N_WEBHOOK_ALERT = os.getenv('N8N_WEBHOOK_ALERT', 'https://lionalpha.app.n8n.cloud/webhook/waha-alerts')

class WAHAKeepAlive:
    def __init__(self):
        self.base_url = WAHA_BASE_URL.rstrip('/')
        self.api_key = WAHA_API_KEY
        self.session = WAHA_SESSION
        self.headers = {
            'X-Api-Key': self.api_key,
            'Content-Type': 'application/json'
        }
        self.consecutive_failures = 0
        self.max_failures = 3
        self.last_check = None
        self.status_file = Path(__file__).parent / 'waha_status.json'

    def save_status(self, status_data):
        """Salva status em arquivo JSON"""
        try:
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump(status_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.warning(f"Erro ao salvar status: {e}")

    def check_health(self):
        """Verifica health do WAHA"""
        try:
            url = f"{self.base_url}/api/sessions"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                logger.info("✅ WAHA ONLINE - Respondendo normalmente")
                self.consecutive_failures = 0
                return True
            else:
                logger.warning(f"⚠️ WAHA respondeu com status {response.status_code}")
                self.consecutive_failures += 1
                return False

        except requests.exceptions.RequestException as e:
            logger.error(f"❌ WAHA OFFLINE - Erro: {e}")
            self.consecutive_failures += 1
            return False

    def check_session_status(self):
        """Verifica status da sessão WhatsApp"""
        try:
            url = f"{self.base_url}/api/sessions/{self.session}"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 404:
                logger.warning(f"⚠️ Sessão '{self.session}' não existe - Criando...")
                return self.create_session()

            if response.status_code == 200:
                data = response.json()
                status = data.get('status', 'UNKNOWN')

                status_emoji = {
                    'WORKING': '✅',
                    'SCAN_QR_CODE': '📱',
                    'FAILED': '❌',
                    'STOPPED': '⏸️'
                }.get(status, '❓')

                logger.info(f"{status_emoji} Sessão WhatsApp: {status}")

                if status == 'WORKING':
                    return {'status': 'ok', 'connected': True}
                elif status == 'SCAN_QR_CODE':
                    qr_url = f"{self.base_url}/api/sessions/{self.session}/auth/qr"
                    logger.warning(f"⚠️ ESCANEAR QR CODE: {qr_url}")
                    self.alert_qr_needed(qr_url)
                    return {'status': 'qr_needed', 'qr_url': qr_url}
                else:
                    return {'status': 'error', 'session_status': status}

        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro ao verificar sessão: {e}")
            return {'status': 'error', 'error': str(e)}

    def create_session(self):
        """Cria nova sessão WAHA"""
        try:
            url = f"{self.base_url}/api/sessions"
            payload = {
                "name": self.session,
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

            response = requests.post(url, headers=self.headers, json=payload, timeout=30)

            if response.status_code in [200, 201]:
                logger.info(f"✅ Sessão '{self.session}' criada com sucesso")
                time.sleep(2)
                return self.start_session()
            else:
                logger.error(f"❌ Erro ao criar sessão: {response.status_code} - {response.text}")
                return {'status': 'error', 'message': 'Falha ao criar sessão'}

        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro ao criar sessão: {e}")
            return {'status': 'error', 'error': str(e)}

    def start_session(self):
        """Inicia sessão WAHA"""
        try:
            url = f"{self.base_url}/api/sessions/{self.session}/start"
            response = requests.post(url, headers=self.headers, timeout=30)

            if response.status_code in [200, 201]:
                logger.info(f"✅ Sessão '{self.session}' iniciada")
                time.sleep(3)
                return self.check_session_status()
            else:
                logger.error(f"❌ Erro ao iniciar sessão: {response.status_code}")
                return {'status': 'error'}

        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro ao iniciar sessão: {e}")
            return {'status': 'error', 'error': str(e)}

    def send_heartbeat(self):
        """Envia heartbeat para manter conexão ativa"""
        try:
            url = f"{self.base_url}/api/sessions/{self.session}/status"
            response = requests.get(url, headers=self.headers, timeout=5)
            return response.status_code == 200
        except:
            return False

    def alert_qr_needed(self, qr_url):
        """Envia alerta via N8N quando QR code necessário"""
        try:
            payload = {
                'type': 'qr_code_needed',
                'service': 'WAHA',
                'session': self.session,
                'timestamp': datetime.now().isoformat(),
                'qr_url': qr_url,
                'message': f'🔔 WhatsApp precisa escanear QR Code',
                'urgency': 'high'
            }

            response = requests.post(N8N_WEBHOOK_ALERT, json=payload, timeout=10)

            if response.status_code == 200:
                logger.info("📧 Alerta QR Code enviado via N8N")
            else:
                logger.warning(f"⚠️ Falha ao enviar alerta: {response.status_code}")

        except Exception as e:
            logger.error(f"❌ Erro ao enviar alerta QR: {e}")

    def alert_service_down(self):
        """Envia alerta quando serviço está offline"""
        try:
            payload = {
                'type': 'service_down',
                'service': 'WAHA',
                'consecutive_failures': self.consecutive_failures,
                'timestamp': datetime.now().isoformat(),
                'message': f'🚨 WAHA OFFLINE - {self.consecutive_failures} falhas consecutivas',
                'urgency': 'critical'
            }

            response = requests.post(N8N_WEBHOOK_ALERT, json=payload, timeout=10)

            if response.status_code == 200:
                logger.info("📧 Alerta de serviço offline enviado")

        except Exception as e:
            logger.error(f"❌ Erro ao enviar alerta: {e}")

    def run(self):
        """Loop principal de monitoramento"""
        logger.info("="*60)
        logger.info("🚀 WAHA Keep-Alive Service INICIADO")
        logger.info("="*60)
        logger.info(f"📡 URL: {self.base_url}")
        logger.info(f"📱 Sessão: {self.session}")
        logger.info(f"⏱️  Intervalo: {CHECK_INTERVAL}s ({CHECK_INTERVAL//60} minutos)")
        logger.info(f"🔔 Alertas: {'Configurados' if N8N_WEBHOOK_ALERT else 'Desabilitados'}")
        logger.info("="*60)

        check_count = 0

        while True:
            try:
                check_count += 1
                logger.info(f"\n{'='*60}")
                logger.info(f"🔍 CHECK #{check_count} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                logger.info(f"{'='*60}")

                # 1. Health check do WAHA
                is_healthy = self.check_health()

                if not is_healthy:
                    if self.consecutive_failures >= self.max_failures:
                        logger.error(f"🚨 ALERTA CRÍTICO - WAHA offline há {self.consecutive_failures} tentativas")
                        self.alert_service_down()

                    status_data = {
                        'timestamp': datetime.now().isoformat(),
                        'waha_online': False,
                        'consecutive_failures': self.consecutive_failures,
                        'check_count': check_count
                    }
                    self.save_status(status_data)

                    logger.info(f"⏳ Aguardando {CHECK_INTERVAL}s antes da próxima tentativa...")
                    time.sleep(CHECK_INTERVAL)
                    continue

                # 2. Verificar sessão WhatsApp
                session_status = self.check_session_status()

                # 3. Enviar heartbeat
                heartbeat_ok = self.send_heartbeat()
                logger.info(f"{'🏓' if heartbeat_ok else '⚠️'} Heartbeat: {'OK' if heartbeat_ok else 'Falhou'}")

                # 4. Salvar status
                status_data = {
                    'timestamp': datetime.now().isoformat(),
                    'waha_online': True,
                    'session_status': session_status,
                    'heartbeat': heartbeat_ok,
                    'consecutive_failures': 0,
                    'check_count': check_count,
                    'next_check': (datetime.now().timestamp() + CHECK_INTERVAL)
                }
                self.save_status(status_data)

                logger.info(f"✅ Check #{check_count} concluído com sucesso")
                logger.info(f"⏰ Próximo check em {CHECK_INTERVAL}s ({datetime.fromtimestamp(status_data['next_check']).strftime('%H:%M:%S')})")

            except KeyboardInterrupt:
                logger.info("\n🛑 Keep-Alive interrompido pelo usuário")
                break
            except Exception as e:
                logger.error(f"❌ Erro inesperado: {e}", exc_info=True)

            time.sleep(CHECK_INTERVAL)

def main():
    """Função principal"""
    try:
        keepalive = WAHAKeepAlive()
        keepalive.run()
    except Exception as e:
        logger.error(f"❌ Erro fatal: {e}", exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main()
