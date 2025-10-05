#!/usr/bin/env python3
"""
Sistema de Monitoramento - FFGYM WhatsApp Reativação
Monitora saúde de todos componentes e gera alertas
Executa a cada 5 minutos via Task Scheduler ou cron
"""

import os
import sys
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import requests
from supabase import create_client, Client
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Configurações
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE')
WAHA_URL = os.getenv('WAHA_BASE_URL', 'http://localhost:3000')
WAHA_SESSION = os.getenv('WAHA_SESSION', 'default')
WAHA_API_KEY = os.getenv('WAHA_API_KEY')

# Thresholds de alerta
TAXA_ERRO_CRITICA = 20.0  # %
TEMPO_SEM_ENVIO_HORAS = 26  # 26h = mais de 1 dia
LEADS_PENDENTES_ALERTA = 100
TEMPO_RESPOSTA_WAHA_MS = 5000  # 5 segundos

# Arquivo de saída
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), 'status_sistema.json')
LOG_FILE = os.path.join(os.path.dirname(__file__), 'monitoramento.log')


class MonitorSistema:
    """Classe principal de monitoramento"""

    def __init__(self):
        self.supabase: Optional[Client] = None
        self.status = {
            'timestamp': datetime.now().isoformat(),
            'componentes': {},
            'alertas': [],
            'metricas': {},
            'saude_geral': 'OK'
        }

    def log(self, mensagem: str, nivel: str = 'INFO'):
        """Registra mensagem no log"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_msg = f"[{timestamp}] [{nivel}] {mensagem}"
        print(log_msg)

        # Append ao arquivo de log
        try:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(log_msg + '\n')
        except Exception as e:
            print(f"[AVISO] Erro ao escrever log: {e}")

    def conectar_supabase(self) -> bool:
        """Testa conexão com Supabase"""
        self.log("Testando conexão Supabase...")

        if not SUPABASE_URL or not SUPABASE_KEY:
            self.status['componentes']['supabase'] = {
                'status': 'ERRO',
                'mensagem': 'Variáveis de ambiente não configuradas'
            }
            self.adicionar_alerta('CRÍTICO', 'Supabase: Credenciais não configuradas')
            return False

        try:
            start_time = time.time()
            self.supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

            # Testa query simples
            result = self.supabase.table('leads').select('id').limit(1).execute()

            tempo_resposta = (time.time() - start_time) * 1000

            self.status['componentes']['supabase'] = {
                'status': 'OK',
                'tempo_resposta_ms': round(tempo_resposta, 2),
                'url': SUPABASE_URL
            }

            self.log(f"Supabase OK (tempo: {tempo_resposta:.2f}ms)")
            return True

        except Exception as e:
            self.status['componentes']['supabase'] = {
                'status': 'ERRO',
                'mensagem': str(e)
            }
            self.adicionar_alerta('CRÍTICO', f'Supabase: Falha na conexão - {e}')
            self.log(f"Erro Supabase: {e}", 'ERRO')
            return False

    def verificar_waha(self) -> bool:
        """Testa saúde do WAHA API"""
        self.log("Testando WAHA API...")

        try:
            start_time = time.time()
            headers = {'X-Api-Key': WAHA_API_KEY} if WAHA_API_KEY else {}

            # Testa endpoint de health
            health_url = f"{WAHA_URL}/api/sessions/{WAHA_SESSION}"
            response = requests.get(health_url, headers=headers, timeout=10)

            tempo_resposta = (time.time() - start_time) * 1000

            if response.status_code == 200:
                session_data = response.json()

                self.status['componentes']['waha'] = {
                    'status': 'OK',
                    'tempo_resposta_ms': round(tempo_resposta, 2),
                    'session_status': session_data.get('status', 'unknown'),
                    'url': WAHA_URL
                }

                # Alerta se sessão não está WORKING
                if session_data.get('status') != 'WORKING':
                    self.adicionar_alerta(
                        'AVISO',
                        f'WAHA: Sessão não está WORKING (status: {session_data.get("status")})'
                    )

                # Alerta se tempo de resposta alto
                if tempo_resposta > TEMPO_RESPOSTA_WAHA_MS:
                    self.adicionar_alerta(
                        'AVISO',
                        f'WAHA: Tempo de resposta alto ({tempo_resposta:.0f}ms > {TEMPO_RESPOSTA_WAHA_MS}ms)'
                    )

                self.log(f"WAHA OK (tempo: {tempo_resposta:.2f}ms, status: {session_data.get('status')})")
                return True
            else:
                raise Exception(f"HTTP {response.status_code}")

        except Exception as e:
            self.status['componentes']['waha'] = {
                'status': 'ERRO',
                'mensagem': str(e)
            }
            self.adicionar_alerta('CRÍTICO', f'WAHA: API não está respondendo - {e}')
            self.log(f"Erro WAHA: {e}", 'ERRO')
            return False

    def coletar_metricas(self):
        """Coleta métricas do banco de dados"""
        self.log("Coletando métricas do sistema...")

        if not self.supabase:
            self.log("Supabase não conectado, pulando métricas", 'AVISO')
            return

        try:
            # Métricas de leads
            total_leads = self.supabase.table('leads').select('id', count='exact').execute()
            leads_ativados = self.supabase.table('leads').select('id', count='exact').eq('whatsapp_ativado', True).execute()
            leads_pendentes = self.supabase.table('leads').select('id', count='exact').eq('consentido', True).eq('whatsapp_ativado', False).eq('opt_out', False).execute()
            leads_opt_out = self.supabase.table('leads').select('id', count='exact').eq('opt_out', True).execute()

            # Métricas de envios hoje
            hoje = datetime.now().date().isoformat()
            envios_hoje = self.supabase.table('whatsapp_envios').select('id', count='exact').gte('enviado_em', hoje).execute()
            sucessos_hoje = self.supabase.table('whatsapp_envios').select('id', count='exact').gte('enviado_em', hoje).eq('status_envio', 'sucesso').execute()
            falhas_hoje = self.supabase.table('whatsapp_envios').select('id', count='exact').gte('enviado_em', hoje).eq('status_envio', 'falha').execute()

            # Último envio
            ultimo_envio = self.supabase.table('whatsapp_envios').select('enviado_em').order('enviado_em', desc=True).limit(1).execute()

            # Calcular taxa de sucesso
            total_envios_hoje = envios_hoje.count or 0
            taxa_sucesso = 0.0
            if total_envios_hoje > 0:
                taxa_sucesso = round((sucessos_hoje.count or 0) * 100.0 / total_envios_hoje, 2)

            self.status['metricas'] = {
                'leads': {
                    'total': total_leads.count or 0,
                    'ativados': leads_ativados.count or 0,
                    'pendentes': leads_pendentes.count or 0,
                    'opt_outs': leads_opt_out.count or 0
                },
                'envios_hoje': {
                    'total': total_envios_hoje,
                    'sucessos': sucessos_hoje.count or 0,
                    'falhas': falhas_hoje.count or 0,
                    'taxa_sucesso_pct': taxa_sucesso
                },
                'ultimo_envio': ultimo_envio.data[0]['enviado_em'] if ultimo_envio.data else None
            }

            # Gerar alertas baseados em métricas
            self.analisar_metricas()

            self.log(f"Métricas coletadas: {total_envios_hoje} envios hoje, taxa sucesso: {taxa_sucesso}%")

        except Exception as e:
            self.log(f"Erro ao coletar métricas: {e}", 'ERRO')
            self.adicionar_alerta('AVISO', f'Métricas: Erro ao coletar dados - {e}')

    def analisar_metricas(self):
        """Analisa métricas e gera alertas"""
        metricas = self.status['metricas']

        # Alerta: Taxa de erro alta
        if metricas['envios_hoje']['total'] > 0:
            taxa_sucesso = metricas['envios_hoje']['taxa_sucesso_pct']
            taxa_erro = 100 - taxa_sucesso

            if taxa_erro > TAXA_ERRO_CRITICA:
                self.adicionar_alerta(
                    'CRÍTICO',
                    f'Taxa de erro alta: {taxa_erro:.1f}% (limite: {TAXA_ERRO_CRITICA}%)'
                )

        # Alerta: Nenhum envio hoje
        if metricas['envios_hoje']['total'] == 0:
            # Verifica se já passou do horário esperado (ex: 9h)
            hora_atual = datetime.now().hour
            if hora_atual >= 10:  # Esperamos que script rode antes das 10h
                self.adicionar_alerta(
                    'AVISO',
                    'Nenhum envio realizado hoje - Script diário pode não ter executado'
                )

        # Alerta: Último envio muito antigo
        if metricas['ultimo_envio']:
            ultimo_envio_dt = datetime.fromisoformat(metricas['ultimo_envio'].replace('Z', '+00:00'))
            horas_sem_envio = (datetime.now(ultimo_envio_dt.tzinfo) - ultimo_envio_dt).total_seconds() / 3600

            if horas_sem_envio > TEMPO_SEM_ENVIO_HORAS:
                self.adicionar_alerta(
                    'AVISO',
                    f'Último envio há {horas_sem_envio:.1f}h atrás (limite: {TEMPO_SEM_ENVIO_HORAS}h)'
                )

        # Alerta: Muitos leads pendentes
        if metricas['leads']['pendentes'] > LEADS_PENDENTES_ALERTA:
            self.adicionar_alerta(
                'AVISO',
                f'{metricas["leads"]["pendentes"]} leads pendentes acumulando (limite: {LEADS_PENDENTES_ALERTA})'
            )

    def adicionar_alerta(self, severidade: str, mensagem: str):
        """Adiciona alerta ao status"""
        alerta = {
            'severidade': severidade,
            'mensagem': mensagem,
            'timestamp': datetime.now().isoformat()
        }
        self.status['alertas'].append(alerta)

        # Atualiza saúde geral
        if severidade == 'CRÍTICO' and self.status['saude_geral'] != 'CRÍTICO':
            self.status['saude_geral'] = 'CRÍTICO'
        elif severidade == 'AVISO' and self.status['saude_geral'] == 'OK':
            self.status['saude_geral'] = 'AVISO'

        self.log(f"[{severidade}] {mensagem}", severidade)

    def salvar_status(self):
        """Salva status em arquivo JSON"""
        try:
            with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.status, f, indent=2, ensure_ascii=False)

            self.log(f"Status salvo em: {OUTPUT_FILE}")

        except Exception as e:
            self.log(f"Erro ao salvar status: {e}", 'ERRO')

    def executar(self):
        """Executa verificação completa"""
        self.log("="*60)
        self.log("Iniciando monitoramento do sistema")
        self.log("="*60)

        # 1. Verificar Supabase
        supabase_ok = self.conectar_supabase()

        # 2. Verificar WAHA
        waha_ok = self.verificar_waha()

        # 3. Coletar métricas (se Supabase OK)
        if supabase_ok:
            self.coletar_metricas()

        # 4. Determinar saúde geral final
        if not supabase_ok or not waha_ok:
            self.status['saude_geral'] = 'CRÍTICO'

        # 5. Salvar resultado
        self.salvar_status()

        # 6. Resumo
        self.log("="*60)
        self.log(f"Monitoramento concluído: {self.status['saude_geral']}")
        self.log(f"Alertas: {len(self.status['alertas'])} encontrados")
        self.log("="*60)

        # 7. Imprimir alertas críticos
        for alerta in self.status['alertas']:
            if alerta['severidade'] == 'CRÍTICO':
                print(f"\n[!] CRÍTICO: {alerta['mensagem']}")

        # Retornar código de saída baseado em saúde
        if self.status['saude_geral'] == 'CRÍTICO':
            sys.exit(1)
        elif self.status['saude_geral'] == 'AVISO':
            sys.exit(2)
        else:
            sys.exit(0)


def main():
    """Função principal"""
    monitor = MonitorSistema()
    monitor.executar()


if __name__ == '__main__':
    main()
