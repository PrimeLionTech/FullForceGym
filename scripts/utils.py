#!/usr/bin/env python3
"""
Utility module with shared functions for WhatsApp automation system
Centralizes common operations to avoid code duplication
"""

import re
from datetime import datetime
from typing import Optional


def normalizar_telefone(telefone: Optional[str]) -> Optional[str]:
    """
    Normaliza telefone para formato E.164: +5565XXXXXXXXX

    Args:
        telefone: Número de telefone em qualquer formato

    Returns:
        Telefone normalizado ou None se inválido

    Examples:
        >>> normalizar_telefone("(65) 99999-9999")
        '+5565999999999'
        >>> normalizar_telefone("65999999999")
        '+5565999999999'
        >>> normalizar_telefone("5565999999999")
        '+5565999999999'
    """
    if not telefone:
        return None

    # Converter para string e remover formatação
    tel = str(telefone).strip()
    tel = re.sub(r'[^\d]', '', tel)  # Remove tudo exceto dígitos

    # Validação básica
    if len(tel) < 8:
        return None

    # Adicionar DDI 55 (Brasil) se não tiver
    if not tel.startswith('55'):
        # Se tem 8 ou 9 dígitos, adicionar DDD 65 (Mato Grosso)
        if len(tel) in [8, 9]:
            tel = '65' + tel
        # Se já tem DDD (10 ou 11 dígitos), só adicionar DDI
        tel = '55' + tel

    # Validar formato final
    if len(tel) not in [12, 13]:  # 5565XXXXXXXX ou 5565XXXXXXXXX
        return None

    return '+' + tel


def normalizar_chat_id(telefone: str) -> str:
    """
    Converte telefone E.164 para formato WAHA chat ID

    Args:
        telefone: Telefone no formato +5565XXXXXXXXX

    Returns:
        Chat ID no formato 5565XXXXXXXXX@c.us

    Examples:
        >>> normalizar_chat_id("+5565999999999")
        '5565999999999@c.us'
    """
    return telefone.replace('+', '') + '@c.us'


def formatar_data(data_iso: Optional[str], formato: str = '%d/%m/%Y') -> str:
    """
    Formata data ISO para formato legível

    Args:
        data_iso: Data no formato ISO (YYYY-MM-DD ou YYYY-MM-DDTHH:MM:SS)
        formato: Formato de saída desejado (padrão: DD/MM/YYYY)

    Returns:
        Data formatada ou 'Data não registrada' se inválida

    Examples:
        >>> formatar_data("2025-10-05T10:30:00Z")
        '05/10/2025'
        >>> formatar_data("2025-10-05")
        '05/10/2025'
    """
    if not data_iso:
        return 'Data não registrada'

    try:
        # Remover timezone 'Z' e converter para objeto datetime
        dt = datetime.fromisoformat(data_iso.replace('Z', '+00:00'))
        return dt.strftime(formato)
    except (ValueError, AttributeError):
        return 'Data não registrada'


def sanitizar_sql(texto: str) -> str:
    """
    Sanitiza texto para uso em SQL (escapa aspas simples)

    Args:
        texto: Texto a ser sanitizado

    Returns:
        Texto com aspas simples escapadas

    Examples:
        >>> sanitizar_sql("O'Reilly")
        "O''Reilly"
    """
    if not texto:
        return ''
    return str(texto).replace("'", "''")


def validar_email(email: Optional[str]) -> bool:
    """
    Valida formato básico de email

    Args:
        email: Email a ser validado

    Returns:
        True se email é válido, False caso contrário

    Examples:
        >>> validar_email("usuario@exemplo.com")
        True
        >>> validar_email("invalido")
        False
    """
    if not email:
        return False

    # Regex simples para validação básica
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, str(email).strip()))


def truncar_texto(texto: str, max_length: int = 50, sufixo: str = '...') -> str:
    """
    Trunca texto para um comprimento máximo

    Args:
        texto: Texto a ser truncado
        max_length: Comprimento máximo
        sufixo: Sufixo a adicionar se truncado

    Returns:
        Texto truncado

    Examples:
        >>> truncar_texto("Texto muito longo aqui", 10)
        'Texto m...'
    """
    if not texto:
        return ''

    texto = str(texto)
    if len(texto) <= max_length:
        return texto

    return texto[:max_length - len(sufixo)] + sufixo


def formatar_timestamp(formato: str = '%d/%m/%Y %H:%M:%S') -> str:
    """
    Retorna timestamp atual formatado

    Args:
        formato: Formato desejado (padrão: DD/MM/YYYY HH:MM:SS)

    Returns:
        Timestamp formatado

    Examples:
        >>> formatar_timestamp()
        '05/10/2025 14:30:45'
    """
    return datetime.now().strftime(formato)


def validar_telefone_brasileiro(telefone: str) -> bool:
    """
    Valida se telefone está em formato brasileiro válido

    Args:
        telefone: Telefone normalizado (+5565XXXXXXXXX)

    Returns:
        True se válido, False caso contrário

    Examples:
        >>> validar_telefone_brasileiro("+5565999999999")
        True
        >>> validar_telefone_brasileiro("+1234567890")
        False
    """
    if not telefone:
        return False

    # Deve começar com +55 (Brasil)
    if not telefone.startswith('+55'):
        return False

    # Remover +55 e validar comprimento
    numero = telefone[3:]

    # DDD (2 dígitos) + telefone (8 ou 9 dígitos)
    return len(numero) in [10, 11] and numero.isdigit()
