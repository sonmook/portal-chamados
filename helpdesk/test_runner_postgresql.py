import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase

from core.runner_postgresql import RunnerPostgresql, validar_destino

CONFIG = {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'nexaltri_test',
          'TEST': {'NAME': 'test_nexaltri_test'}}


class ProtecaoRegressaoPostgresqlTests(SimpleTestCase):
    def test_recusa_perfis_de_desenvolvimento_e_producao(self):
        for modulo in ('core.settings', 'core.settings_production', 'core.settings_postgres_restore_test'):
            with self.subTest(modulo=modulo), self.assertRaises(ValueError):
                validar_destino(CONFIG, modulo)

    def test_recusa_backend_ou_nomes_diferentes_do_ambiente_isolado(self):
        for config in (dict(CONFIG, ENGINE='django.db.backends.sqlite3'),
                       dict(CONFIG, NAME='banco_operacional'),
                       dict(CONFIG, TEST={'NAME': 'nexaltri_test'}),
                       dict(CONFIG, TEST={})):
            with self.subTest(config=config), self.assertRaises(ValueError):
                validar_destino(config, 'core.settings_postgres_test')
        validar_destino(CONFIG, 'core.settings_postgres_test')

    def test_filtro_nao_cria_banco_nem_e_registrado_como_suite_completa(self):
        with tempfile.TemporaryDirectory() as tmp, patch('core.runner_postgresql.ROOT', Path(tmp)), \
                patch('core.runner_postgresql.settings', SimpleNamespace(
                    DATABASES={'default': CONFIG}, SETTINGS_MODULE='core.settings_postgres_test')), \
                patch('django.test.runner.DiscoverRunner.run_tests') as executar:
            with redirect_stdout(StringIO()), self.assertRaisesRegex(ValueError, 'sem filtros'):
                RunnerPostgresql(verbosity=0).run_tests(['helpdesk.test_postgres_ambiente'])
            executar.assert_not_called()
            dados = json.loads((Path(tmp) / 'artifacts/postgresql-completo/relatorio.json').read_text())
            self.assertEqual(dados['status'], 'falhou')
            self.assertEqual(dados['testes'], 0)

    def test_recusa_sobrescreve_resultado_antigo_sem_publicar_segredos(self):
        with tempfile.TemporaryDirectory() as tmp, patch('core.runner_postgresql.ROOT', Path(tmp)), \
                patch('core.runner_postgresql.settings', SimpleNamespace(
                    DATABASES={'default': dict(CONFIG, PASSWORD='segredo-nao-publicavel')},
                    SETTINGS_MODULE='core.settings_production')), \
                patch('django.test.runner.DiscoverRunner.run_tests') as executar:
            destino = Path(tmp) / 'artifacts/postgresql-completo/relatorio.json'
            destino.parent.mkdir(parents=True)
            destino.write_text('{"status":"aprovado"}')
            with redirect_stdout(StringIO()), self.assertRaises(ValueError):
                RunnerPostgresql(verbosity=0).run_tests([])
            executar.assert_not_called()
            self.assertEqual(json.loads(destino.read_text())['status'], 'falhou')
            self.assertNotIn('segredo-nao-publicavel', destino.read_text())
