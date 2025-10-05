#!/usr/bin/env python3
"""
Configuration module for WhatsApp automation system
Centralizes all configuration and environment variables
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()


class Config:
    """Classe de configuração centralizada"""

    # Supabase
    SUPABASE_URL: str = os.getenv('SUPABASE_URL', '')
    SUPABASE_SERVICE_ROLE: str = os.getenv('SUPABASE_SERVICE_ROLE', '')

    # WAHA (WhatsApp API)
    WAHA_BASE_URL: str = os.getenv('WAHA_BASE_URL', 'http://localhost:3000')
    WAHA_SEND_TEXT_PATH: str = os.getenv('WAHA_SEND_TEXT_PATH', '/api/sendText')
    WAHA_SESSION: str = os.getenv('WAHA_SESSION', 'default')
    WAHA_API_KEY: Optional[str] = os.getenv('WAHA_API_KEY')

    # Limites e configurações operacionais
    LIMITE_DIARIO: int = int(os.getenv('LIMITE_DIARIO', '30'))
    TIMEOUT_PADRAO: int = int(os.getenv('TIMEOUT_PADRAO', '30'))
    MAX_RETRIES: int = int(os.getenv('MAX_RETRIES', '3'))
    RETRY_DELAY: int = int(os.getenv('RETRY_DELAY', '2'))  # segundos

    # Mensagens
    MENSAGEM_TEMPLATE: str = """Ola {nome}!

Notamos que voce esta inativo ha algum tempo. Estamos com novidades e gostariamos de reconecta-lo!

Para cancelar mensagens futuras, responda PARAR.

---
Voce autorizou o recebimento em {data_consentimento}."""

    # Configurações de logging
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOG_DATE_FORMAT: str = '%Y-%m-%d %H:%M:%S'

    @classmethod
    def validar(cls) -> tuple[bool, list[str]]:
        """
        Valida se todas as configurações necessárias estão presentes

        Returns:
            Tupla (is_valid, erros) onde is_valid é booleano e erros é lista de mensagens
        """
        erros = []

        if not cls.SUPABASE_URL:
            erros.append("SUPABASE_URL não configurada")
        elif 'supabase.co' not in cls.SUPABASE_URL:
            erros.append("SUPABASE_URL inválida")

        if not cls.SUPABASE_SERVICE_ROLE:
            erros.append("SUPABASE_SERVICE_ROLE não configurada")
        elif len(cls.SUPABASE_SERVICE_ROLE) < 100:
            erros.append("SUPABASE_SERVICE_ROLE parece inválida (muito curta)")

        if not cls.WAHA_BASE_URL:
            erros.append("WAHA_BASE_URL não configurada")

        if cls.LIMITE_DIARIO < 1 or cls.LIMITE_DIARIO > 100:
            erros.append(f"LIMITE_DIARIO inválido: {cls.LIMITE_DIARIO} (deve estar entre 1 e 100)")

        return (len(erros) == 0, erros)

    @classmethod
    def obter_url_completa_waha(cls) -> str:
        """Retorna URL completa do endpoint WAHA"""
        return f"{cls.WAHA_BASE_URL}{cls.WAHA_SEND_TEXT_PATH}"

    @classmethod
    def obter_headers_waha(cls) -> dict[str, str]:
        """Retorna headers para requisições WAHA"""
        headers = {'Content-Type': 'application/json'}
        if cls.WAHA_API_KEY:
            headers['X-Api-Key'] = cls.WAHA_API_KEY
        return headers

    @classmethod
    def exibir_resumo(cls) -> None:
        """Exibe resumo das configurações (sem expor secrets)"""
        print("=== CONFIGURAÇÕES ===")
        print(f"Supabase URL: {cls.SUPABASE_URL}")
        print(f"Supabase Key: {'Configurada (' + str(len(cls.SUPABASE_SERVICE_ROLE)) + ' chars)' if cls.SUPABASE_SERVICE_ROLE else 'NÃO CONFIGURADA'}")
        print(f"WAHA URL: {cls.WAHA_BASE_URL}")
        print(f"WAHA Session: {cls.WAHA_SESSION}")
        print(f"WAHA API Key: {'Configurada' if cls.WAHA_API_KEY else 'Não configurada'}")
        print(f"Limite Diário: {cls.LIMITE_DIARIO}")
        print(f"Timeout: {cls.TIMEOUT_PADRAO}s")
        print(f"Max Retries: {cls.MAX_RETRIES}")
        print(f"Log Level: {cls.LOG_LEVEL}")
        print("=" * 50)
