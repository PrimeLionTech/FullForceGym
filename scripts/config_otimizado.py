#!/usr/bin/env python3
"""
Configuracao centralizada do sistema
"""

import os
from typing import Tuple, List
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuracao centralizada"""

    SUPABASE_URL = os.getenv('SUPABASE_URL')
    SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE')
    WAHA_BASE_URL = os.getenv('WAHA_BASE_URL')
    WAHA_SEND_TEXT_PATH = os.getenv('WAHA_SEND_TEXT_PATH', '/api/sendText')
    WAHA_SESSION = os.getenv('WAHA_SESSION', 'default')
    WAHA_API_KEY = os.getenv('WAHA_API_KEY')
    LIMITE_DIARIO = int(os.getenv('LIMITE_DIARIO', '30'))

    RETRY_MAX_ATTEMPTS = int(os.getenv('RETRY_MAX_ATTEMPTS', '3'))
    RETRY_BACKOFF_FACTOR = float(os.getenv('RETRY_BACKOFF_FACTOR', '2.0'))
    RETRY_INITIAL_DELAY = float(os.getenv('RETRY_INITIAL_DELAY', '2.0'))

    @classmethod
    def validar(cls) -> Tuple[bool, List[str]]:
        """Valida configuracoes obrigatorias"""
        erros = []
        if not cls.SUPABASE_URL:
            erros.append('SUPABASE_URL nao configurado')
        if not cls.SUPABASE_KEY:
            erros.append('SUPABASE_SERVICE_ROLE nao configurado')
        if not cls.WAHA_BASE_URL:
            erros.append('WAHA_BASE_URL nao configurado')
        return (len(erros) == 0, erros)

    @classmethod
    def get_waha_url(cls) -> str:
        return f"{cls.WAHA_BASE_URL}{cls.WAHA_SEND_TEXT_PATH}"

    @classmethod
    def get_waha_headers(cls) -> dict:
        if cls.WAHA_API_KEY:
            return {'X-Api-Key': cls.WAHA_API_KEY}
        return {}
