#!/usr/bin/env python3
"""
Script para exportar dados de um lead (LGPD Art. 18, II - Portabilidade)
Gera arquivo JSON completo com todos os dados pessoais e histórico
Atende ao direito de portabilidade da LGPD
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path
from supabase import create_client, Client
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE')


def validar_ambiente():
    """Valida variáveis de ambiente"""
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("[ERRO] Configure SUPABASE_URL e SUPABASE_SERVICE_ROLE no .env")
        sys.exit(1)
    print("[OK] Variáveis de ambiente validadas")


def buscar_lead_por_telefone(supabase: Client, telefone: str) -> dict:
    """Busca lead pelo telefone"""
    try:
        response = supabase.table('leads').select('*').eq('telefone', telefone).execute()

        if not response.data:
            print(f"[ERRO] Lead não encontrado: {telefone}")
            return None

        return response.data[0]

    except Exception as e:
        print(f"[ERRO] Falha ao buscar lead: {e}")
        return None


def buscar_historico_envios(supabase: Client, lead_id: str) -> list:
    """Busca histórico de envios do lead"""
    try:
        response = supabase.table('whatsapp_envios').select('*').eq('lead_id', lead_id).order('enviado_em', desc=True).execute()
        return response.data or []
    except Exception as e:
        print(f"[AVISO] Erro ao buscar histórico de envios: {e}")
        return []


def buscar_historico_consentimento(supabase: Client, lead_id: str) -> list:
    """Busca histórico de alterações no consentimento"""
    try:
        response = supabase.table('lgpd_historico_consentimento').select('*').eq('lead_id', lead_id).order('data_alteracao', desc=True).execute()
        return response.data or []
    except Exception as e:
        print(f"[AVISO] Erro ao buscar histórico de consentimento: {e}")
        return []


def buscar_logs_auditoria(supabase: Client, lead_id: str) -> list:
    """Busca logs de auditoria relacionados ao lead"""
    try:
        response = supabase.table('lgpd_audit_log').select('*').eq('lead_id', lead_id).order('criado_em', desc=True).execute()
        return response.data or []
    except Exception as e:
        print(f"[AVISO] Erro ao buscar logs de auditoria: {e}")
        return []


def exportar_via_funcao_sql(supabase: Client, telefone: str) -> dict:
    """
    Exporta dados usando a função exportar_dados_lead() do banco
    (Método recomendado - utiliza função SQL otimizada)
    """
    try:
        response = supabase.rpc('exportar_dados_lead', {'p_telefone': telefone}).execute()

        if response.data:
            return response.data
        else:
            print("[AVISO] Função SQL retornou dados vazios")
            return None

    except Exception as e:
        print(f"[AVISO] Função SQL não disponível (executar lgpd_compliance.sql): {e}")
        return None


def exportar_dados_completos(supabase: Client, telefone: str) -> dict:
    """
    Exporta dados completos do lead
    Inclui: dados pessoais, histórico de envios, consentimento, auditoria
    """
    print(f"\n>> Exportando dados de: {telefone}")

    # Tentar usar função SQL otimizada primeiro
    dados_sql = exportar_via_funcao_sql(supabase, telefone)
    if dados_sql:
        print("[OK] Dados exportados via função SQL")
        return dados_sql

    # Fallback: buscar manualmente
    print("[INFO] Buscando dados manualmente...")

    lead = buscar_lead_por_telefone(supabase, telefone)
    if not lead:
        return None

    lead_id = lead['id']

    # Montar estrutura completa
    dados_completos = {
        'dados_pessoais': {
            'id': lead['id'],
            'nome': lead['nome'],
            'telefone': lead['telefone'],
            'email': lead.get('email'),
            'criado_em': lead['criado_em'],
            'atualizado_em': lead['atualizado_em']
        },
        'consentimento': {
            'consentido': lead['consentido'],
            'data_consentimento': lead.get('data_consentimento'),
            'origem_consentimento': lead.get('origem_consentimento'),
            'historico': buscar_historico_consentimento(supabase, lead_id)
        },
        'opt_out': {
            'opt_out': lead['opt_out'],
            'data_opt_out': lead.get('data_opt_out')
        },
        'whatsapp': {
            'ativado': lead['whatsapp_ativado'],
            'historico_envios': buscar_historico_envios(supabase, lead_id)
        },
        'retencao': {
            'data_exclusao_programada': lead.get('data_exclusao_programada')
        },
        'auditoria': {
            'logs_acesso': buscar_logs_auditoria(supabase, lead_id)
        },
        'metadata': {
            'data_exportacao': datetime.now().isoformat(),
            'formato': 'JSON',
            'versao': '1.0',
            'base_legal': 'LGPD Art. 18, II - Direito à portabilidade'
        }
    }

    print("[OK] Dados exportados manualmente")
    return dados_completos


def salvar_arquivo_json(dados: dict, telefone: str, pasta_saida: str = 'exports'):
    """Salva dados em arquivo JSON"""
    # Criar pasta se não existir
    Path(pasta_saida).mkdir(parents=True, exist_ok=True)

    # Nome do arquivo com timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    telefone_limpo = telefone.replace('+', '').replace(' ', '')
    nome_arquivo = f"{pasta_saida}/lead_{telefone_limpo}_{timestamp}.json"

    # Salvar JSON formatado
    with open(nome_arquivo, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=2, default=str)

    print(f"\n[OK] Arquivo salvo: {nome_arquivo}")
    return nome_arquivo


def registrar_auditoria_exportacao(supabase: Client, lead_id: str, telefone: str):
    """Registra log de auditoria da exportação"""
    try:
        supabase.table('lgpd_audit_log').insert({
            'tabela': 'leads',
            'operacao': 'EXPORTACAO_DADOS',
            'lead_id': lead_id,
            'usuario': 'exportar_dados_lead.py',
            'motivo': 'Exercício do direito de portabilidade - LGPD Art. 18, II',
            'dados_acessados': {'telefone': telefone, 'metodo': 'script_exportacao'}
        }).execute()

        print("[LOG] Auditoria registrada")

    except Exception as e:
        print(f"[AVISO] Erro ao registrar auditoria: {e}")


def exibir_resumo(dados: dict):
    """Exibe resumo dos dados exportados"""
    print("\n" + "=" * 60)
    print("   RESUMO DA EXPORTAÇÃO")
    print("=" * 60)

    # Extrair informações chave
    if 'dados_pessoais' in dados:
        dp = dados['dados_pessoais']
        print(f"\nNome: {dp.get('nome', 'N/A')}")
        print(f"Telefone: {dp.get('telefone', 'N/A')}")
        print(f"Email: {dp.get('email', 'N/A')}")

    if 'consentimento' in dados:
        cons = dados['consentimento']
        print(f"\nConsentimento: {'SIM' if cons.get('consentido') else 'NÃO'}")
        print(f"Data: {cons.get('data_consentimento', 'N/A')}")
        print(f"Origem: {cons.get('origem_consentimento', 'N/A')}")

    if 'whatsapp' in dados:
        wpp = dados['whatsapp']
        envios = wpp.get('historico_envios', [])
        print(f"\nEnvios WhatsApp: {len(envios)} mensagens")

    if 'auditoria' in dados:
        logs = dados['auditoria'].get('logs_acesso', [])
        print(f"Logs de auditoria: {len(logs)} registros")

    print("\n" + "=" * 60)


def main():
    """Fluxo principal"""
    print("=" * 60)
    print("   EXPORTAÇÃO DE DADOS DO LEAD (LGPD Art. 18, II)")
    print("=" * 60)

    # Validar argumentos
    if len(sys.argv) < 2:
        print("\nUso: python exportar_dados_lead.py <TELEFONE>")
        print("\nExemplos:")
        print("  python exportar_dados_lead.py +5565999999999")
        print("  python exportar_dados_lead.py 5565999999999")
        sys.exit(1)

    telefone = sys.argv[1]

    # Normalizar telefone
    if not telefone.startswith('+'):
        telefone = '+' + telefone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')

    print(f"\nTelefone: {telefone}")
    print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")

    # Validar ambiente
    validar_ambiente()

    # Conectar Supabase
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("[OK] Conectado ao Supabase\n")

    # Exportar dados
    dados = exportar_dados_completos(supabase, telefone)

    if not dados:
        print("\n[ERRO] Não foi possível exportar os dados")
        sys.exit(1)

    # Salvar arquivo
    arquivo = salvar_arquivo_json(dados, telefone)

    # Registrar auditoria
    if 'dados_pessoais' in dados:
        lead_id = dados['dados_pessoais'].get('id')
        if lead_id:
            registrar_auditoria_exportacao(supabase, lead_id, telefone)

    # Exibir resumo
    exibir_resumo(dados)

    print(f"\n[SUCESSO] Dados exportados com sucesso!")
    print(f"Arquivo: {arquivo}")
    print("\nEste arquivo pode ser enviado ao titular para cumprir o direito de portabilidade.")
    print("=" * 60)


if __name__ == '__main__':
    main()
