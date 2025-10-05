#!/usr/bin/env python3
"""
Modulo de utilitarios compartilhados
Centraliza funcoes usadas em multiplos scripts
"""

import re
from datetime import datetime
from typing import Optional


def normalizar_telefone(telefone: str) -> str:
    """
    Normaliza telefone para formato E.164
    Input: Varios formatos (55 65 9999-9999, (65) 99999-9999, etc)
    Output: +5565999999999
    """
    if not telefone:
        return ''
    digitos = re.sub(r'\D', '', str(telefone))
    if not digitos.startswith('55'):
        digitos = '55' + digitos
    return '+' + digitos


def normalizar_chat_id(telefone: str) -> str:
    """
    Converte telefone para formato WAHA
    Input: +5565999999999
    Output: 5565999999999@c.us
    """
    return telefone.replace('+', '') + '@c.us'


def formatar_data(data_iso: str, formato: str = '%d/%m/%Y') -> str:
    """Formata data ISO para formato brasileiro"""
    if not data_iso:
        return 'data nao registrada'
    try:
        dt = datetime.fromisoformat(data_iso.replace('Z', '+00:00'))
        return dt.strftime(formato)
    except:
        return data_iso


def sanitizar_texto(texto: str, max_length: int = 1000) -> str:
    """Sanitiza texto para uso em mensagens"""
    if not texto:
        return ''
    texto_limpo = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', str(texto))
    if len(texto_limpo) > max_length:
        texto_limpo = texto_limpo[:max_length] + '...'
    return texto_limpo


def validar_telefone_brasileiro(telefone: str) -> bool:
    """Valida se telefone brasileiro esta correto"""
    if not telefone:
        return False
    digitos = telefone.replace('+', '')
    if len(digitos) != 13:
        return False
    if not digitos.startswith('55'):
        return False
    ddd = int(digitos[2:4])
    if ddd < 11 or ddd > 99:
        return False
    return True


def ofuscar_telefone(telefone: str) -> str:
    """Ofusca telefone para logs (LGPD)"""
    if not telefone or len(telefone) < 8:
        return '****'
    return telefone[:6] + '****' + telefone[-4:]
