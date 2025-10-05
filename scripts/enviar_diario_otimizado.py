#!/usr/bin/env python3
"""
Script otimizado para envio diário de mensagens WhatsApp via WAHA
Versão melhorada com retry logic, logging estruturado e tratamento de erros
LGPD compliant - requer consentimento prévio
"""

import sys
from supabase import create_client, Client

from config import Config
from logger import criar_logger
from waha_client import WAHAClient
from utils import formatar_data, formatar_timestamp

logger = criar_logger(__name__)


class GerenciadorEnvios:
    """Gerencia o processo de envio de mensagens"""

    def __init__(self):
        self.config = Config
        self.supabase: Client = None
        self.waha_client: WAHAClient = None
        self.estatisticas = {
            'total': 0,
            'sucessos': 0,
            'falhas': 0,
            'inicio': formatar_timestamp()
        }

    def validar_ambiente(self) -> bool:
        """Valida configurações antes de executar"""
        logger.info("Validando configurações...")

        is_valid, erros = self.config.validar()

        if not is_valid:
            logger.error("Configuração inválida:")
            for erro in erros:
                logger.error(f"  - {erro}")
            return False

        logger.info("Configurações validadas com sucesso")
        return True

    def inicializar_supabase(self) -> bool:
        """Inicializa cliente Supabase"""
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

    def inicializar_waha(self) -> bool:
        """Inicializa cliente WAHA e verifica saúde"""
        try:
            self.waha_client = WAHAClient()

            # Verificar saúde da API
            if not self.waha_client.verificar_saude():
                logger.warning("WAHA health check falhou, mas continuando...")

            # Verificar status da sessão
            session = self.waha_client.obter_status_sessao()
            if session:
                status = session.get('status', 'UNKNOWN')
                if status not in ['WORKING', 'CONNECTED']:
                    logger.warning(f"Sessão WhatsApp não está ativa: {status}")
                    logger.warning("Pode ser necessário escanear QR Code")

            logger.info("Cliente WAHA inicializado")
            return True

        except Exception as e:
            logger.error(f"Erro ao inicializar WAHA: {e}")
            return False

    def buscar_leads(self) -> list:
        """Busca leads prontos para ativação"""
        try:
            logger.info(f"Buscando até {self.config.LIMITE_DIARIO} leads...")

            response = self.supabase.table('leads_para_ativar')\
                .select('*')\
                .limit(self.config.LIMITE_DIARIO)\
                .execute()

            leads = response.data
            logger.info(f"Encontrados {len(leads)} leads para processar")
            return leads

        except Exception as e:
            logger.error(f"Erro ao buscar leads: {e}")
            return []

    def processar_lead(self, lead: dict, numero: int, total: int) -> bool:
        """
        Processa um lead individual

        Args:
            lead: Dados do lead
            numero: Número atual (para logging)
            total: Total de leads

        Returns:
            True se sucesso, False se falha
        """
        logger.info(f"[{numero}/{total}] Processando: {lead['nome']} ({lead['telefone']})")

        # Preparar mensagem personalizada
        data_consent = formatar_data(lead.get('data_consentimento'))
        mensagem = self.config.MENSAGEM_TEMPLATE.format(
            nome=lead['nome'],
            data_consentimento=data_consent
        )

        # Enviar WhatsApp
        resultado = self.waha_client.enviar_mensagem(
            telefone=lead['telefone'],
            mensagem=mensagem,
            retry=True
        )

        # Registrar log de envio (sempre, sucesso ou falha)
        self._registrar_log(lead, mensagem, resultado)

        # Marcar como ativado apenas se sucesso
        if resultado['sucesso']:
            self._marcar_como_ativado(lead['id'])
            self.estatisticas['sucessos'] += 1
            logger.info(f"[{numero}/{total}] ✓ Enviado com sucesso")
            return True
        else:
            self.estatisticas['falhas'] += 1
            logger.error(f"[{numero}/{total}] ✗ Falha no envio: {resultado.get('erro', 'Erro desconhecido')}")
            return False

    def _registrar_log(self, lead: dict, mensagem: str, resultado: dict) -> None:
        """Registra log de envio no Supabase"""
        try:
            log_data = {
                'lead_id': lead['id'],
                'mensagem': mensagem[:500],  # Limitar tamanho
                'status_envio': resultado['status'],
                'resposta': str(resultado.get('resposta', resultado.get('erro', '')))[:500],
                'codigo_erro': resultado.get('erro', None)
            }

            self.supabase.table('whatsapp_envios').insert(log_data).execute()
            logger.debug(f"Log registrado para lead {lead['id']}")

        except Exception as e:
            logger.warning(f"Erro ao registrar log para lead {lead['id']}: {e}")

    def _marcar_como_ativado(self, lead_id: str) -> None:
        """Marca lead como whatsapp_ativado=true"""
        try:
            self.supabase.table('leads')\
                .update({'whatsapp_ativado': True})\
                .eq('id', lead_id)\
                .execute()

            logger.debug(f"Lead {lead_id} marcado como ativado")

        except Exception as e:
            logger.warning(f"Erro ao marcar lead {lead_id}: {e}")

    def exibir_resumo(self) -> None:
        """Exibe resumo da execução"""
        fim = formatar_timestamp()

        print("\n" + "=" * 70)
        print("RESUMO DA EXECUÇÃO")
        print("=" * 70)
        print(f"Início:          {self.estatisticas['inicio']}")
        print(f"Fim:             {fim}")
        print(f"Total processado: {self.estatisticas['total']}")
        print(f"Sucessos:        {self.estatisticas['sucessos']} ({self._calcular_taxa_sucesso():.1f}%)")
        print(f"Falhas:          {self.estatisticas['falhas']}")
        print("=" * 70)

    def _calcular_taxa_sucesso(self) -> float:
        """Calcula taxa de sucesso em percentual"""
        if self.estatisticas['total'] == 0:
            return 0.0
        return (self.estatisticas['sucessos'] / self.estatisticas['total']) * 100

    def executar(self) -> int:
        """
        Execução principal do script

        Returns:
            Código de saída (0 = sucesso, 1 = erro)
        """
        logger.info("=" * 70)
        logger.info("INICIANDO ENVIO DIÁRIO DE WHATSAPP")
        logger.info("=" * 70)

        # 1. Validar ambiente
        if not self.validar_ambiente():
            return 1

        # 2. Inicializar Supabase
        if not self.inicializar_supabase():
            return 1

        # 3. Inicializar WAHA
        if not self.inicializar_waha():
            return 1

        # 4. Buscar leads
        leads = self.buscar_leads()

        if not leads:
            logger.info("Nenhum lead para processar hoje")
            return 0

        self.estatisticas['total'] = len(leads)

        # 5. Processar cada lead
        logger.info("=" * 70)
        logger.info("PROCESSANDO LEADS")
        logger.info("=" * 70)

        for i, lead in enumerate(leads, 1):
            try:
                self.processar_lead(lead, i, len(leads))
            except Exception as e:
                logger.error(f"Erro inesperado ao processar lead {i}: {e}")
                self.estatisticas['falhas'] += 1

        # 6. Exibir resumo
        self.exibir_resumo()

        # Retornar código de erro se houve falhas
        return 0 if self.estatisticas['falhas'] == 0 else 1


def main():
    """Ponto de entrada do script"""
    try:
        gerenciador = GerenciadorEnvios()
        codigo_saida = gerenciador.executar()
        sys.exit(codigo_saida)

    except KeyboardInterrupt:
        logger.warning("\nExecução interrompida pelo usuário")
        sys.exit(130)

    except Exception as e:
        logger.critical(f"Erro fatal: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
