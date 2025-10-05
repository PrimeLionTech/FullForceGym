#!/usr/bin/env python3
"""
Logging module for WhatsApp automation system
Provides structured logging with levels and formatting
"""

import logging
import sys
from typing import Optional
from config import Config


class Logger:
    """Classe para logging estruturado"""

    _loggers = {}

    @classmethod
    def obter(cls, nome: str = __name__) -> logging.Logger:
        """
        Obtém ou cria um logger com o nome especificado

        Args:
            nome: Nome do logger (geralmente __name__ do módulo)

        Returns:
            Logger configurado
        """
        if nome in cls._loggers:
            return cls._loggers[nome]

        logger = logging.getLogger(nome)
        logger.setLevel(getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO))

        # Evitar duplicação de handlers
        if not logger.handlers:
            # Handler para console
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)

            # Formatação
            formatter = logging.Formatter(
                Config.LOG_FORMAT,
                datefmt=Config.LOG_DATE_FORMAT
            )
            console_handler.setFormatter(formatter)

            logger.addHandler(console_handler)

        cls._loggers[nome] = logger
        return logger

    @classmethod
    def adicionar_file_handler(cls, nome: str, arquivo: str) -> None:
        """
        Adiciona file handler a um logger existente

        Args:
            nome: Nome do logger
            arquivo: Caminho do arquivo de log
        """
        logger = cls.obter(nome)

        file_handler = logging.FileHandler(arquivo, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)

        formatter = logging.Formatter(
            Config.LOG_FORMAT,
            datefmt=Config.LOG_DATE_FORMAT
        )
        file_handler.setFormatter(formatter)

        logger.addHandler(file_handler)


def criar_logger(nome: str) -> logging.Logger:
    """
    Função helper para criar logger rapidamente

    Args:
        nome: Nome do logger

    Returns:
        Logger configurado
    """
    return Logger.obter(nome)
