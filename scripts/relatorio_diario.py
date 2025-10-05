#!/usr/bin/env python3
"""
Script para gerar relatório de envios do dia em formato HTML
Fornece análise detalhada de performance e estatísticas
"""

import sys
from datetime import datetime, date
from typing import List, Dict
from supabase import create_client, Client

from config import Config
from logger import criar_logger
from utils import formatar_data, formatar_timestamp

logger = criar_logger(__name__)


class GeradorRelatorio:
    """Gera relatório de envios diários"""

    def __init__(self, data_alvo: date = None):
        self.config = Config
        self.supabase: Client = None
        self.data_alvo = data_alvo or date.today()
        self.dados = {
            'envios': [],
            'total': 0,
            'sucessos': 0,
            'falhas': 0,
            'taxa_sucesso': 0.0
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

    def buscar_envios_do_dia(self) -> List[Dict]:
        """Busca todos os envios do dia especificado"""
        try:
            logger.info(f"Buscando envios do dia {self.data_alvo}...")

            # Query para buscar envios do dia com join em leads
            response = self.supabase.table('whatsapp_envios')\
                .select('*, leads(nome, telefone, email)')\
                .gte('enviado_em', f'{self.data_alvo}T00:00:00')\
                .lt('enviado_em', f'{self.data_alvo}T23:59:59')\
                .order('enviado_em', desc=True)\
                .execute()

            envios = response.data
            logger.info(f"Encontrados {len(envios)} envios")
            return envios

        except Exception as e:
            logger.error(f"Erro ao buscar envios: {e}")
            return []

    def processar_dados(self, envios: List[Dict]) -> None:
        """Processa dados dos envios"""
        self.dados['envios'] = envios
        self.dados['total'] = len(envios)

        for envio in envios:
            if envio['status_envio'] == 'sucesso':
                self.dados['sucessos'] += 1
            else:
                self.dados['falhas'] += 1

        if self.dados['total'] > 0:
            self.dados['taxa_sucesso'] = (self.dados['sucessos'] / self.dados['total']) * 100

    def gerar_html(self) -> str:
        """Gera relatório em HTML"""
        html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório de Envios WhatsApp - {self.data_alvo.strftime('%d/%m/%Y')}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
        }}
        .header p {{
            margin: 10px 0 0 0;
            opacity: 0.9;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .stat-card h3 {{
            margin: 0 0 10px 0;
            color: #666;
            font-size: 14px;
            text-transform: uppercase;
        }}
        .stat-card .value {{
            font-size: 32px;
            font-weight: bold;
            color: #333;
        }}
        .stat-card.success .value {{
            color: #10b981;
        }}
        .stat-card.error .value {{
            color: #ef4444;
        }}
        .stat-card.rate .value {{
            color: #3b82f6;
        }}
        table {{
            width: 100%;
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            border-collapse: collapse;
        }}
        thead {{
            background-color: #f9fafb;
        }}
        th {{
            padding: 15px;
            text-align: left;
            font-weight: 600;
            color: #374151;
            border-bottom: 2px solid #e5e7eb;
        }}
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #f3f4f6;
        }}
        tr:hover {{
            background-color: #f9fafb;
        }}
        .status {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }}
        .status.sucesso {{
            background-color: #d1fae5;
            color: #065f46;
        }}
        .status.falha {{
            background-color: #fee2e2;
            color: #991b1b;
        }}
        .footer {{
            margin-top: 30px;
            text-align: center;
            color: #6b7280;
            font-size: 14px;
        }}
        .empty-state {{
            background: white;
            padding: 60px 20px;
            text-align: center;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .empty-state h2 {{
            color: #6b7280;
            margin: 0;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Relatório de Envios WhatsApp</h1>
        <p>Data: {self.data_alvo.strftime('%d/%m/%Y')} | Gerado em: {formatar_timestamp()}</p>
    </div>

    <div class="stats">
        <div class="stat-card">
            <h3>Total de Envios</h3>
            <div class="value">{self.dados['total']}</div>
        </div>
        <div class="stat-card success">
            <h3>Sucessos</h3>
            <div class="value">{self.dados['sucessos']}</div>
        </div>
        <div class="stat-card error">
            <h3>Falhas</h3>
            <div class="value">{self.dados['falhas']}</div>
        </div>
        <div class="stat-card rate">
            <h3>Taxa de Sucesso</h3>
            <div class="value">{self.dados['taxa_sucesso']:.1f}%</div>
        </div>
    </div>
"""

        if self.dados['envios']:
            html += """
    <table>
        <thead>
            <tr>
                <th>Horário</th>
                <th>Nome</th>
                <th>Telefone</th>
                <th>Status</th>
                <th>Resposta</th>
            </tr>
        </thead>
        <tbody>
"""
            for envio in self.dados['envios']:
                lead = envio.get('leads', {})
                nome = lead.get('nome', 'N/A') if lead else 'N/A'
                telefone = lead.get('telefone', 'N/A') if lead else 'N/A'
                horario = formatar_data(envio['enviado_em'], '%H:%M:%S')
                status = envio['status_envio']
                status_class = 'sucesso' if status == 'sucesso' else 'falha'
                resposta = envio.get('codigo_erro') or envio.get('resposta', '')
                resposta_truncada = resposta[:50] + '...' if len(str(resposta)) > 50 else resposta

                html += f"""
            <tr>
                <td>{horario}</td>
                <td>{nome}</td>
                <td>{telefone}</td>
                <td><span class="status {status_class}">{status.upper()}</span></td>
                <td title="{resposta}">{resposta_truncada}</td>
            </tr>
"""

            html += """
        </tbody>
    </table>
"""
        else:
            html += """
    <div class="empty-state">
        <h2>Nenhum envio registrado nesta data</h2>
    </div>
"""

        html += f"""
    <div class="footer">
        <p>Sistema de Reativação WhatsApp - FFGYM | LGPD Compliant</p>
        <p>Limite diário configurado: {self.config.LIMITE_DIARIO} mensagens</p>
    </div>
</body>
</html>
"""
        return html

    def salvar_relatorio(self, html: str, arquivo: str = None) -> str:
        """Salva relatório em arquivo HTML"""
        if not arquivo:
            arquivo = f"relatorio_{self.data_alvo.strftime('%Y%m%d')}.html"

        try:
            with open(arquivo, 'w', encoding='utf-8') as f:
                f.write(html)

            logger.info(f"Relatório salvo em: {arquivo}")
            return arquivo

        except Exception as e:
            logger.error(f"Erro ao salvar relatório: {e}")
            return None

    def executar(self) -> int:
        """Executa geração de relatório"""
        logger.info(f"Gerando relatório para {self.data_alvo}...")

        if not self.conectar_supabase():
            return 1

        # Buscar envios
        envios = self.buscar_envios_do_dia()

        # Processar dados
        self.processar_dados(envios)

        # Gerar HTML
        html = self.gerar_html()

        # Salvar arquivo
        arquivo = self.salvar_relatorio(html)

        if arquivo:
            print(f"\n✓ Relatório gerado com sucesso: {arquivo}")
            print(f"\n📊 Resumo:")
            print(f"  Total: {self.dados['total']}")
            print(f"  Sucessos: {self.dados['sucessos']}")
            print(f"  Falhas: {self.dados['falhas']}")
            print(f"  Taxa de sucesso: {self.dados['taxa_sucesso']:.1f}%")
            return 0
        else:
            return 1


def main():
    """Ponto de entrada"""
    try:
        # Permitir especificar data via argumento (formato: YYYY-MM-DD)
        data_alvo = None
        if len(sys.argv) > 1:
            try:
                data_alvo = datetime.strptime(sys.argv[1], '%Y-%m-%d').date()
            except ValueError:
                logger.error("Formato de data inválido. Use: YYYY-MM-DD")
                sys.exit(1)

        gerador = GeradorRelatorio(data_alvo)
        codigo_saida = gerador.executar()
        sys.exit(codigo_saida)

    except KeyboardInterrupt:
        logger.warning("\nGeração interrompida pelo usuário")
        sys.exit(130)

    except Exception as e:
        logger.critical(f"Erro fatal: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
