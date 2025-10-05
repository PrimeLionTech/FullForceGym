#!/usr/bin/env python3
"""
WAHA API Client with retry logic and circuit breaker
Handles all WhatsApp API communication
"""

import time
import requests
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

from config import Config
from logger import criar_logger
from utils import normalizar_chat_id, formatar_data

logger = criar_logger(__name__)


class CircuitBreaker:
    """
    Circuit Breaker pattern para proteger contra falhas em cascata
    Estados: CLOSED (normal), OPEN (bloqueado), HALF_OPEN (testando recuperação)
    """

    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout  # segundos
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN

    def call(self, func, *args, **kwargs):
        """Executa função com circuit breaker"""
        if self.state == 'OPEN':
            if datetime.now() - self.last_failure_time > timedelta(seconds=self.timeout):
                logger.info("Circuit breaker: Tentando recuperação (HALF_OPEN)")
                self.state = 'HALF_OPEN'
            else:
                logger.error("Circuit breaker: ABERTO - bloqueando chamada")
                raise Exception("Circuit breaker está ABERTO")

        try:
            result = func(*args, **kwargs)
            self.on_success()
            return result
        except Exception as e:
            self.on_failure()
            raise e

    def on_success(self):
        """Chamado quando operação é bem-sucedida"""
        self.failure_count = 0
        if self.state == 'HALF_OPEN':
            logger.info("Circuit breaker: Recuperado (CLOSED)")
            self.state = 'CLOSED'

    def on_failure(self):
        """Chamado quando operação falha"""
        self.failure_count += 1
        self.last_failure_time = datetime.now()

        if self.failure_count >= self.failure_threshold:
            logger.error(f"Circuit breaker: ABRINDO após {self.failure_count} falhas")
            self.state = 'OPEN'


class WAHAClient:
    """Cliente para API WAHA com retry logic e circuit breaker"""

    def __init__(self):
        self.base_url = Config.WAHA_BASE_URL
        self.session_name = Config.WAHA_SESSION
        self.timeout = Config.TIMEOUT_PADRAO
        self.max_retries = Config.MAX_RETRIES
        self.retry_delay = Config.RETRY_DELAY
        self.circuit_breaker = CircuitBreaker()

    def enviar_mensagem(
        self,
        telefone: str,
        mensagem: str,
        retry: bool = True
    ) -> Dict[str, Any]:
        """
        Envia mensagem WhatsApp com retry automático

        Args:
            telefone: Telefone no formato +5565XXXXXXXXX
            mensagem: Texto da mensagem
            retry: Se True, tenta novamente em caso de falha

        Returns:
            Dict com resultado: {'sucesso': bool, 'resposta': dict, 'status': str}
        """
        chat_id = normalizar_chat_id(telefone)

        payload = {
            'chatId': chat_id,
            'text': mensagem,
            'session': self.session_name
        }

        url = Config.obter_url_completa_waha()
        headers = Config.obter_headers_waha()

        # Tentar com retry
        tentativa = 0
        ultimo_erro = None

        while tentativa < (self.max_retries if retry else 1):
            tentativa += 1

            try:
                logger.debug(f"Tentativa {tentativa}/{self.max_retries}: Enviando para {chat_id}")

                # Executar com circuit breaker
                response = self.circuit_breaker.call(
                    self._fazer_requisicao,
                    url,
                    payload,
                    headers
                )

                if response.status_code == 201:
                    logger.info(f"Mensagem enviada com sucesso para {telefone}")
                    return {
                        'sucesso': True,
                        'resposta': response.json(),
                        'status': 'sucesso',
                        'tentativas': tentativa
                    }
                else:
                    logger.warning(f"Status inesperado {response.status_code} para {telefone}")
                    ultimo_erro = f"Status {response.status_code}: {response.text[:200]}"

            except requests.exceptions.Timeout:
                logger.warning(f"Timeout na tentativa {tentativa} para {telefone}")
                ultimo_erro = f"Timeout após {self.timeout}s"

            except requests.exceptions.ConnectionError as e:
                logger.warning(f"Erro de conexão na tentativa {tentativa}: {e}")
                ultimo_erro = f"Erro de conexão: {str(e)[:100]}"

            except requests.exceptions.RequestException as e:
                logger.warning(f"Erro na requisição tentativa {tentativa}: {e}")
                ultimo_erro = f"Erro de requisição: {str(e)[:100]}"

            except Exception as e:
                logger.error(f"Erro inesperado na tentativa {tentativa}: {e}")
                ultimo_erro = f"Erro inesperado: {str(e)[:100]}"

            # Aguardar antes de retry (exponential backoff)
            if tentativa < self.max_retries:
                delay = self.retry_delay * (2 ** (tentativa - 1))  # 2s, 4s, 8s...
                logger.debug(f"Aguardando {delay}s antes de retry...")
                time.sleep(delay)

        # Todas as tentativas falharam
        logger.error(f"Falha ao enviar para {telefone} após {tentativa} tentativas")
        return {
            'sucesso': False,
            'erro': ultimo_erro,
            'status': 'falha',
            'tentativas': tentativa
        }

    def _fazer_requisicao(
        self,
        url: str,
        payload: dict,
        headers: dict
    ) -> requests.Response:
        """Faz requisição HTTP (método interno para circuit breaker)"""
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=self.timeout
        )
        response.raise_for_status()
        return response

    def verificar_saude(self) -> bool:
        """
        Verifica se API WAHA está respondendo

        Returns:
            True se saudável, False caso contrário
        """
        try:
            url = f"{self.base_url}/health"
            response = requests.get(url, timeout=10)
            is_healthy = response.status_code == 200

            if is_healthy:
                logger.info("WAHA health check: OK")
            else:
                logger.warning(f"WAHA health check: Status {response.status_code}")

            return is_healthy

        except Exception as e:
            logger.error(f"WAHA health check: FALHOU - {e}")
            return False

    def obter_status_sessao(self) -> Optional[Dict[str, Any]]:
        """
        Obtém status da sessão WhatsApp

        Returns:
            Dict com status ou None se erro
        """
        try:
            url = f"{self.base_url}/api/sessions"
            headers = Config.obter_headers_waha()
            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                sessions = response.json()
                if sessions:
                    session = sessions[0] if isinstance(sessions, list) else sessions
                    logger.info(f"Sessão WhatsApp: {session.get('status', 'UNKNOWN')}")
                    return session

            logger.warning(f"Não foi possível obter status da sessão: {response.status_code}")
            return None

        except Exception as e:
            logger.error(f"Erro ao obter status da sessão: {e}")
            return None
