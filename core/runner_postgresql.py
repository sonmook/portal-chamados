"""Regressão Django completa, limitada ao ambiente PostgreSQL de testes."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from time import perf_counter

from django.conf import settings
from django.test.runner import DiscoverRunner

from .version import VERSION

ROOT = Path(__file__).resolve().parent.parent


def validar_destino(config, modulo):
    if modulo != 'core.settings_postgres_test':
        raise ValueError('Use somente core.settings_postgres_test para a regressão PostgreSQL.')
    if (config.get('ENGINE') != 'django.db.backends.postgresql'
            or config.get('NAME') != 'nexaltri_test'
            or config.get('TEST', {}).get('NAME') != 'test_nexaltri_test'):
        raise ValueError('A regressão exige nexaltri_test e o banco temporário test_nexaltri_test.')


def identificador(teste):
    # Subtestes podem incluir valores de parâmetros; publicar somente a identidade.
    return teste.id().split(' (', 1)[0]


class RunnerPostgresql(DiscoverRunner):
    def run_suite(self, suite, **kwargs):
        self.resultado = super().run_suite(suite, **kwargs)
        return self.resultado

    def run_tests(self, test_labels, **kwargs):
        inicio = perf_counter()
        self.resultado = None
        commit = os.environ.get('NEXALTRI_VALIDACAO_COMMIT', '')
        relatorio = {
            'status': 'em_execucao', 'escopo': 'regressao_django_completa',
            'backend_padrao': 'postgresql', 'banco_temporario': 'test_nexaltri_test',
            'versao': VERSION, 'commit': commit if re.fullmatch(r'[0-9a-f]{40}', commit) else None,
            'inicio_utc': datetime.now(timezone.utc).isoformat(),
            'testes': 0, 'falhas': [], 'erros': [], 'ignorados': [],
            'falhas_esperadas': [], 'sucessos_inesperados': [],
        }
        destino = ROOT / 'artifacts' / 'postgresql-completo' / 'relatorio.json'
        destino.parent.mkdir(parents=True, exist_ok=True)

        def gravar():
            destino.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

        gravar()  # Uma execução nova nunca reutiliza um relatório aprovado antigo.
        try:
            validar_destino(settings.DATABASES['default'], settings.SETTINGS_MODULE)
            if (test_labels or self.test_name_patterns or self.tags or self.exclude_tags
                    or self.pattern != 'test*.py' or self.keepdb or self.parallel > 1):
                raise ValueError('Execute a suíte completa sem filtros, keepdb ou paralelismo.')
            codigo = super().run_tests(test_labels, **kwargs)
            resultado = self.resultado
            if resultado is not None:
                relatorio.update(
                    testes=resultado.testsRun,
                    falhas=[identificador(t) for t, _ in resultado.failures],
                    erros=[identificador(t) for t, _ in resultado.errors],
                    ignorados=[{'teste': identificador(t), 'motivo': motivo}
                               for t, motivo in resultado.skipped],
                    falhas_esperadas=[identificador(t) for t, _ in resultado.expectedFailures],
                    sucessos_inesperados=[identificador(t) for t in resultado.unexpectedSuccesses],
                )
            if resultado is None or resultado.testsRun == 0:
                codigo = max(codigo, 1)
            relatorio['status'] = 'aprovado' if codigo == 0 else 'falhou'
            return codigo
        except BaseException as erro:
            # Não copiar mensagens/tracebacks, conexão, senhas ou fixtures no JSON.
            relatorio.update(status='falhou', tipo_erro=type(erro).__name__)
            raise
        finally:
            relatorio['duracao_segundos'] = round(perf_counter() - inicio, 3)
            gravar()
            print(f"Regressão PostgreSQL: {relatorio['status']}; {relatorio['testes']} testes; "
                  f"{len(relatorio['ignorados'])} ignorados. Relatório: {destino}")
