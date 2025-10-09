#!/usr/bin/env python3
"""
WAHA Monitor - Sistema Simples de Monitoramento 24/7
Versao sem emojis para compatibilidade Windows
"""

import os
import sys
import requests
import time
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Carregar .env
env_path = Path(__file__).parent / '.env'
load_dotenv(env_path)

# Configuracoes
WAHA_BASE_URL = os.getenv('WAHA_BASE_URL', 'https://lionalpha.up.railway.app')
WAHA_API_KEY = os.getenv('WAHA_API_KEY', '440fa5b14e78d74c819c4e0ae40abdfa59330216b323ef5c566a14d4013c5fa9')
WAHA_SESSION = os.getenv('WAHA_SESSION', 'default')
CHECK_INTERVAL = int(os.getenv('KEEPALIVE_INTERVAL', '300'))  # 5 minutos
N8N_WEBHOOK = os.getenv('N8N_WEBHOOK_ALERT', '')

class WAHAMonitor:
    def __init__(self):
        self.base_url = WAHA_BASE_URL.rstrip('/')
        self.api_key = WAHA_API_KEY
        self.session = WAHA_SESSION
        self.headers = {
            'X-Api-Key': self.api_key,
            'Content-Type': 'application/json'
        }
        self.failures = 0
        self.max_failures = 3
        self.status_file = Path(__file__).parent / 'waha_status.json'
        self.log_file = Path(__file__).parent / 'waha_monitor.log'

    def log(self, message):
        """Log com timestamp"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] {message}"
        print(log_message)

        # Salvar em arquivo
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_message + '\n')
        except:
            pass

    def check_waha(self):
        """Verifica se WAHA esta online"""
        try:
            # Primeiro tenta endpoint publico
            url = f"{self.base_url}/health"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                self.log("[OK] WAHA online - endpoint /health respondeu")
                self.failures = 0
                return True

        except Exception as e:
            self.log(f"[WARN] Endpoint /health falhou: {e}")

        # Tenta endpoint de sessoes
        try:
            url = f"{self.base_url}/api/sessions"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                self.log("[OK] WAHA online - endpoint /api/sessions respondeu")
                self.failures = 0
                return True
            elif response.status_code == 401:
                self.log("[ERRO] WAHA online MAS API Key invalida!")
                self.failures += 1
                return False
            else:
                self.log(f"[WARN] WAHA respondeu com status {response.status_code}")
                self.failures += 1
                return False

        except Exception as e:
            self.log(f"[ERRO] WAHA offline: {e}")
            self.failures += 1
            return False

    def check_session(self):
        """Verifica status da sessao WhatsApp"""
        try:
            url = f"{self.base_url}/api/sessions/{self.session}"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 404:
                self.log(f"[WARN] Sessao '{self.session}' nao existe")
                return {'status': 'not_found'}

            if response.status_code == 401:
                self.log("[ERRO] Autenticacao falhou - verifique WAHA_API_KEY")
                return {'status': 'auth_error'}

            if response.status_code == 200:
                data = response.json()
                status = data.get('status', 'UNKNOWN')
                self.log(f"[INFO] Sessao WhatsApp: {status}")
                return {'status': 'ok', 'whatsapp_status': status, 'data': data}

            return {'status': 'error', 'code': response.status_code}

        except Exception as e:
            self.log(f"[ERRO] Falha ao verificar sessao: {e}")
            return {'status': 'error', 'error': str(e)}

    def save_status(self, data):
        """Salva status em JSON"""
        try:
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.log(f"[WARN] Erro ao salvar status: {e}")

    def send_alert(self, alert_type, message):
        """Envia alerta via N8N"""
        if not N8N_WEBHOOK:
            return

        try:
            payload = {
                'type': alert_type,
                'service': 'WAHA',
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'failures': self.failures
            }

            response = requests.post(N8N_WEBHOOK, json=payload, timeout=10)
            if response.status_code == 200:
                self.log("[OK] Alerta enviado via N8N")
            else:
                self.log(f"[WARN] Falha ao enviar alerta: {response.status_code}")

        except Exception as e:
            self.log(f"[ERRO] Erro ao enviar alerta: {e}")

    def run(self):
        """Loop principal"""
        self.log("="*60)
        self.log("WAHA Monitor Service INICIADO")
        self.log("="*60)
        self.log(f"URL: {self.base_url}")
        self.log(f"Sessao: {self.session}")
        self.log(f"Intervalo: {CHECK_INTERVAL}s ({CHECK_INTERVAL//60} min)")
        self.log(f"N8N Alerts: {'Habilitado' if N8N_WEBHOOK else 'Desabilitado'}")
        self.log("="*60)

        check_count = 0

        while True:
            try:
                check_count += 1
                self.log("")
                self.log("="*60)
                self.log(f"CHECK #{check_count} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                self.log("="*60)

                # 1. Verificar WAHA
                waha_ok = self.check_waha()

                if not waha_ok:
                    if self.failures >= self.max_failures:
                        msg = f"WAHA OFFLINE - {self.failures} falhas consecutivas"
                        self.log(f"[CRITICO] {msg}")
                        self.send_alert('service_down', msg)

                    status_data = {
                        'timestamp': datetime.now().isoformat(),
                        'waha_online': False,
                        'failures': self.failures,
                        'check_count': check_count
                    }
                    self.save_status(status_data)

                    self.log(f"[INFO] Aguardando {CHECK_INTERVAL}s...")
                    time.sleep(CHECK_INTERVAL)
                    continue

                # 2. Verificar sessao WhatsApp
                session_info = self.check_session()

                # 3. Salvar status
                status_data = {
                    'timestamp': datetime.now().isoformat(),
                    'waha_online': True,
                    'session': session_info,
                    'failures': self.failures,
                    'check_count': check_count,
                    'next_check_at': datetime.fromtimestamp(
                        time.time() + CHECK_INTERVAL
                    ).isoformat()
                }
                self.save_status(status_data)

                self.log(f"[OK] Check #{check_count} concluido")
                self.log(f"[INFO] Proximo check em {CHECK_INTERVAL}s")

            except KeyboardInterrupt:
                self.log("[INFO] Monitor interrompido pelo usuario")
                break
            except Exception as e:
                self.log(f"[ERRO] Erro inesperado: {e}")

            time.sleep(CHECK_INTERVAL)

def main():
    """Ponto de entrada"""
    try:
        monitor = WAHAMonitor()
        monitor.run()
    except Exception as e:
        print(f"ERRO FATAL: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
