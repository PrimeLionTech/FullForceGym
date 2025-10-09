#!/usr/bin/env python3
"""
Script para validar formato de telefones antes de inserir no banco
Identifica números inválidos e gera relatório
"""

import sys
from typing import List, Dict, Tuple
from supabase import create_client, Client

from config import Config
from logger import criar_logger
from utils import normalizar_telefone, validar_telefone_brasileiro

logger = criar_logger(__name__)


class ValidadorNumeros:
    """Valida números de telefone no banco de dados"""

    def __init__(self):
        self.config = Config
        self.supabase: Client = None
        self.resultados = {
            'total': 0,
            'validos': 0,
            'invalidos': 0,
            'duplicados': 0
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

    def buscar_todos_leads(self) -> List[Dict]:
        """Busca todos os leads do banco"""
        try:
            logger.info("Buscando todos os leads...")
            response = self.supabase.table('leads').select('id, nome, telefone').execute()
            leads = response.data
            logger.info(f"Encontrados {len(leads)} leads")
            return leads

        except Exception as e:
            logger.error(f"Erro ao buscar leads: {e}")
            return []

    def validar_lead(self, lead: Dict) -> Tuple[bool, str]:
        """
        Valida telefone de um lead

        Args:
            lead: Dict com dados do lead

        Returns:
            Tuple (is_valid, motivo)
        """
        telefone = lead.get('telefone')

        if not telefone:
            return False, "Telefone vazio"

        # Verificar se está em formato E.164
        if not telefone.startswith('+'):
            return False, "Não está em formato E.164 (sem +)"

        # Validar se é telefone brasileiro válido
        if not validar_telefone_brasileiro(telefone):
            return False, "Formato brasileiro inválido"

        # Verificar comprimento
        if len(telefone) not in [13, 14]:  # +5565XXXXXXXX ou +5565XXXXXXXXX
            return False, f"Comprimento inválido ({len(telefone)} caracteres)"

        # Verificar se tem apenas dígitos após o +
        numeros = telefone[1:]
        if not numeros.isdigit():
            return False, "Contém caracteres não numéricos"

        return True, "OK"

    def identificar_duplicados(self, leads: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Identifica telefones duplicados

        Args:
            leads: Lista de leads

        Returns:
            Dict com telefones duplicados e suas ocorrências
        """
        telefones_map = {}

        for lead in leads:
            telefone = lead.get('telefone')
            if telefone:
                if telefone not in telefones_map:
                    telefones_map[telefone] = []
                telefones_map[telefone].append(lead)

        # Retornar apenas os duplicados
        duplicados = {tel: ocorrencias for tel, ocorrencias in telefones_map.items() if len(ocorrencias) > 1}
        return duplicados

    def validar_todos(self) -> None:
        """Valida todos os leads e gera relatório"""
        leads = self.buscar_todos_leads()

        if not leads:
            logger.warning("Nenhum lead encontrado para validar")
            return

        self.resultados['total'] = len(leads)

        invalidos = []

        logger.info("Validando telefones...")

        for lead in leads:
            is_valid, motivo = self.validar_lead(lead)

            if is_valid:
                self.resultados['validos'] += 1
            else:
                self.resultados['invalidos'] += 1
                invalidos.append({
                    'id': lead['id'],
                    'nome': lead['nome'],
                    'telefone': lead.get('telefone', 'N/A'),
                    'motivo': motivo
                })

        # Verificar duplicados
        duplicados = self.identificar_duplicados(leads)
        self.resultados['duplicados'] = len(duplicados)

        # Exibir relatório
        self._exibir_relatorio(invalidos, duplicados)

    def _exibir_relatorio(self, invalidos: List[Dict], duplicados: Dict) -> None:
        """Exibe relatório de validação"""
        print("\n" + "=" * 80)
        print("RELATÓRIO DE VALIDAÇÃO DE NÚMEROS")
        print("=" * 80)
        print(f"Total de leads:      {self.resultados['total']}")
        print(f"Números válidos:     {self.resultados['validos']} ({self._percentual('validos'):.1f}%)")
        print(f"Números inválidos:   {self.resultados['invalidos']} ({self._percentual('invalidos'):.1f}%)")
        print(f"Números duplicados:  {self.resultados['duplicados']}")
        print("=" * 80)

        # Listar inválidos
        if invalidos:
            print("\n" + "-" * 80)
            print("NÚMEROS INVÁLIDOS ENCONTRADOS:")
            print("-" * 80)
            for inv in invalidos[:20]:  # Limitar a 20
                print(f"ID: {inv['id']}")
                print(f"  Nome:     {inv['nome']}")
                print(f"  Telefone: {inv['telefone']}")
                print(f"  Motivo:   {inv['motivo']}")
                print()

            if len(invalidos) > 20:
                print(f"... e mais {len(invalidos) - 20} números inválidos")

        # Listar duplicados
        if duplicados:
            print("\n" + "-" * 80)
            print("NÚMEROS DUPLICADOS ENCONTRADOS:")
            print("-" * 80)
            for telefone, ocorrencias in list(duplicados.items())[:10]:
                print(f"Telefone: {telefone} ({len(ocorrencias)} ocorrências)")
                for oc in ocorrencias:
                    print(f"  - ID: {oc['id']}, Nome: {oc['nome']}")
                print()

            if len(duplicados) > 10:
                print(f"... e mais {len(duplicados) - 10} números duplicados")

        print("=" * 80)

        # Recomendações
        if invalidos or duplicados:
            print("\nRECOMENDAÇÕES:")
            if invalidos:
                print("  1. Revisar e corrigir números inválidos")
                print("  2. Considerar executar script limpar_leads_invalidos.py")
            if duplicados:
                print("  3. Remover leads duplicados manualmente")
                print("  4. Manter apenas o registro mais recente")

    def _percentual(self, chave: str) -> float:
        """Calcula percentual"""
        if self.resultados['total'] == 0:
            return 0.0
        return (self.resultados[chave] / self.resultados['total']) * 100

    def executar(self) -> int:
        """Executa validação"""
        logger.info("Iniciando validação de números...")

        if not self.conectar_supabase():
            return 1

        self.validar_todos()

        return 0


def main():
    """Ponto de entrada"""
    try:
        validador = ValidadorNumeros()
        codigo_saida = validador.executar()
        sys.exit(codigo_saida)

    except KeyboardInterrupt:
        logger.warning("\nValidação interrompida pelo usuário")
        sys.exit(130)

    except Exception as e:
        logger.critical(f"Erro fatal: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
