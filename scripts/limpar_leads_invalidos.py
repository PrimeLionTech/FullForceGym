#!/usr/bin/env python3
"""
Script para limpar/marcar leads com números inválidos após X tentativas
Remove ou marca leads que falharam repetidamente
"""

import sys
from typing import List, Dict
from supabase import create_client, Client

from config import Config
from logger import criar_logger

logger = criar_logger(__name__)


class LimpadorLeads:
    """Limpa leads com múltiplas falhas de envio"""

    def __init__(self, max_tentativas: int = 3, modo: str = 'marcar'):
        self.config = Config
        self.supabase: Client = None
        self.max_tentativas = max_tentativas
        self.modo = modo  # 'marcar' ou 'deletar'
        self.estatisticas = {
            'analisados': 0,
            'problematicos': 0,
            'limpos': 0
        }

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

    def identificar_leads_problematicos(self) -> List[Dict]:
        """
        Identifica leads com múltiplas falhas de envio

        Returns:
            Lista de leads problemáticos com contagem de falhas
        """
        try:
            logger.info(f"Identificando leads com mais de {self.max_tentativas} falhas...")

            # Buscar todos os envios com falha
            response = self.supabase.table('whatsapp_envios')\
                .select('lead_id, status_envio')\
                .eq('status_envio', 'falha')\
                .execute()

            envios_falha = response.data

            # Contar falhas por lead
            contagem_falhas = {}
            for envio in envios_falha:
                lead_id = envio['lead_id']
                contagem_falhas[lead_id] = contagem_falhas.get(lead_id, 0) + 1

            # Filtrar leads com falhas >= max_tentativas
            leads_problematicos = []
            for lead_id, falhas in contagem_falhas.items():
                if falhas >= self.max_tentativas:
                    # Buscar dados do lead
                    lead_response = self.supabase.table('leads')\
                        .select('*')\
                        .eq('id', lead_id)\
                        .execute()

                    if lead_response.data:
                        lead = lead_response.data[0]
                        lead['total_falhas'] = falhas
                        leads_problematicos.append(lead)

            logger.info(f"Encontrados {len(leads_problematicos)} leads problemáticos")
            return leads_problematicos

        except Exception as e:
            logger.error(f"Erro ao identificar leads problemáticos: {e}")
            return []

    def marcar_como_invalido(self, lead_id: str) -> bool:
        """
        Marca lead como inválido (opt_out=true)

        Args:
            lead_id: ID do lead

        Returns:
            True se sucesso, False se erro
        """
        try:
            self.supabase.table('leads')\
                .update({
                    'opt_out': True,
                    'observacoes': 'Marcado como inválido por múltiplas falhas de envio'
                })\
                .eq('id', lead_id)\
                .execute()

            logger.debug(f"Lead {lead_id} marcado como inválido")
            return True

        except Exception as e:
            logger.error(f"Erro ao marcar lead {lead_id}: {e}")
            return False

    def deletar_lead(self, lead_id: str) -> bool:
        """
        Deleta lead do banco

        Args:
            lead_id: ID do lead

        Returns:
            True se sucesso, False se erro
        """
        try:
            # IMPORTANTE: Deletar primeiro os envios relacionados (cascade)
            self.supabase.table('whatsapp_envios')\
                .delete()\
                .eq('lead_id', lead_id)\
                .execute()

            # Depois deletar o lead
            self.supabase.table('leads')\
                .delete()\
                .eq('id', lead_id)\
                .execute()

            logger.debug(f"Lead {lead_id} deletado")
            return True

        except Exception as e:
            logger.error(f"Erro ao deletar lead {lead_id}: {e}")
            return False

    def processar_leads(self, leads: List[Dict]) -> None:
        """Processa lista de leads problemáticos"""
        self.estatisticas['analisados'] = len(leads)
        self.estatisticas['problematicos'] = len(leads)

        if not leads:
            logger.info("Nenhum lead problemático para processar")
            return

        print("\n" + "=" * 80)
        print(f"LEADS PROBLEMÁTICOS IDENTIFICADOS: {len(leads)}")
        print("=" * 80)

        for lead in leads:
            print(f"\nID: {lead['id']}")
            print(f"  Nome:          {lead['nome']}")
            print(f"  Telefone:      {lead['telefone']}")
            print(f"  Total falhas:  {lead['total_falhas']}")

        # Confirmar ação
        print("\n" + "=" * 80)
        if self.modo == 'marcar':
            print(f"Modo: MARCAR como inválido (opt_out=true)")
        else:
            print(f"Modo: DELETAR permanentemente")

        confirmacao = input("\nDeseja continuar? (sim/não): ").strip().lower()

        if confirmacao not in ['sim', 's', 'yes', 'y']:
            logger.info("Operação cancelada pelo usuário")
            return

        # Processar cada lead
        for lead in leads:
            if self.modo == 'marcar':
                sucesso = self.marcar_como_invalido(lead['id'])
            else:
                sucesso = self.deletar_lead(lead['id'])

            if sucesso:
                self.estatisticas['limpos'] += 1

        logger.info(f"Processados {self.estatisticas['limpos']} leads")

    def exibir_resumo(self) -> None:
        """Exibe resumo da operação"""
        print("\n" + "=" * 80)
        print("RESUMO DA LIMPEZA")
        print("=" * 80)
        print(f"Leads analisados:     {self.estatisticas['analisados']}")
        print(f"Leads problemáticos:  {self.estatisticas['problematicos']}")
        print(f"Leads processados:    {self.estatisticas['limpos']}")
        print(f"Modo utilizado:       {self.modo.upper()}")
        print(f"Max tentativas:       {self.max_tentativas}")
        print("=" * 80)

    def executar(self) -> int:
        """Executa limpeza"""
        logger.info("Iniciando limpeza de leads inválidos...")

        if not self.conectar_supabase():
            return 1

        # Identificar leads problemáticos
        leads = self.identificar_leads_problematicos()

        # Processar leads
        self.processar_leads(leads)

        # Exibir resumo
        self.exibir_resumo()

        return 0


def main():
    """Ponto de entrada"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Limpa leads com múltiplas falhas de envio'
    )
    parser.add_argument(
        '--max-tentativas',
        type=int,
        default=3,
        help='Número máximo de tentativas antes de considerar inválido (padrão: 3)'
    )
    parser.add_argument(
        '--modo',
        choices=['marcar', 'deletar'],
        default='marcar',
        help='Modo de limpeza: marcar como inválido ou deletar (padrão: marcar)'
    )

    args = parser.parse_args()

    try:
        limpador = LimpadorLeads(
            max_tentativas=args.max_tentativas,
            modo=args.modo
        )
        codigo_saida = limpador.executar()
        sys.exit(codigo_saida)

    except KeyboardInterrupt:
        logger.warning("\nLimpeza interrompida pelo usuário")
        sys.exit(130)

    except Exception as e:
        logger.critical(f"Erro fatal: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
