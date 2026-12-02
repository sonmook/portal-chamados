from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from django.test import SimpleTestCase

from scripts.banco_homologacao import PostgresTemporario

CONFIG = {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'nexaltri_test',
          'TEST': {'NAME': 'test_nexaltri_test'}, 'HOST': 'banco', 'USER': 'nexaltri_test'}


class BancoNavegadorTests(SimpleTestCase):
    def ambiente(self):
        return PostgresTemporario(Path('/temporario-do-teste'), CONFIG, 'core.settings_postgres_test')

    def test_perfil_operacional_recusado_antes_de_conectar(self):
        with patch('helpdesk.backups_postgres.conectar') as conectar:
            with self.assertRaises(ValueError):
                PostgresTemporario(Path('/nao-usar'), CONFIG, 'core.settings_production')
        conectar.assert_not_called()

    def test_recusa_consulta_fora_dos_bancos_que_criou(self):
        dados = self.ambiente()
        with patch('helpdesk.backups_postgres.conectar') as conectar, \
                patch('helpdesk.backups_postgres.inventario') as inventario:
            for nome in ('nexaltri_test', 'test_nexaltri_test', 'postgres', dados.origem):
                with self.subTest(nome=nome), self.assertRaises(ValueError):
                    dados.ler(nome, 'SELECT 1')
                with self.assertRaises(ValueError):
                    dados.retrato(nome)
        conectar.assert_not_called()
        inventario.assert_not_called()

    def test_colisao_na_criacao_nunca_exclui_o_banco_existente(self):
        dados = self.ambiente()
        admin = MagicMock()
        admin.execute.side_effect = RuntimeError('Banco já existente')
        with patch('helpdesk.backups_postgres.conectar') as conectar:
            conectar.return_value.__enter__.return_value = admin
            with self.assertRaises(RuntimeError):
                dados.iniciar(SimpleNamespace())
            dados.limpar()
        self.assertEqual(dados.criados, [])
        self.assertEqual(admin.execute.call_count, 1)
        self.assertTrue(admin.execute.call_args.args[0].startswith('CREATE DATABASE'))

    def test_limpeza_exclui_somente_origem_e_restaurado_criados_pelo_roteiro(self):
        dados = self.ambiente()
        admin = MagicMock()
        with patch('helpdesk.backups_postgres.conectar') as conectar, \
                patch('helpdesk.backups_postgres.criar_backup'), \
                patch('helpdesk.backups_postgres.restaurar_backup', return_value={
                    'media': '/temporario-do-teste/restaurado/media', 'tabelas': 34, 'arquivos': 2}):
            conectar.return_value.__enter__.return_value = admin
            settings = SimpleNamespace()
            dados.iniciar(settings)
            self.assertEqual(settings.DATABASES['default']['NAME'], dados.origem)
            dados.recuperar(Path('/temporario-do-teste'))
            dados.limpar()
        consultas = [c.args[0] for c in admin.execute.call_args_list]
        self.assertEqual(consultas[1:], [f'DROP DATABASE "{dados.restaurado}" WITH (FORCE)',
                                       f'DROP DATABASE "{dados.origem}" WITH (FORCE)'])
        self.assertFalse(any('"nexaltri_test"' in c or '"test_nexaltri_test"' in c for c in consultas))
        self.assertEqual(dados.informacoes['bancos_temporarios_removidos'], 2)

    def test_colisao_na_recuperacao_nao_exclui_destino_de_terceiros(self):
        dados = self.ambiente()
        admin = MagicMock()
        with patch('helpdesk.backups_postgres.conectar') as conectar, \
                patch('helpdesk.backups_postgres.criar_backup'), \
                patch('helpdesk.backups_postgres.restaurar_backup', side_effect=ValueError('Destino já existe')):
            conectar.return_value.__enter__.return_value = admin
            dados.iniciar(SimpleNamespace())
            with self.assertRaises(ValueError):
                dados.recuperar(Path('/temporario-do-teste'))
            dados.limpar()
        self.assertEqual(admin.execute.call_args.args[0], f'DROP DATABASE "{dados.origem}" WITH (FORCE)')
        self.assertNotIn(dados.restaurado, ' '.join(c.args[0] for c in admin.execute.call_args_list))
