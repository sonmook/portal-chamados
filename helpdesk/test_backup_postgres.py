"""Integridade de cópias e recuperação real em banco PostgreSQL novo."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest import skipUnless
from unittest.mock import patch
from uuid import uuid4

from django.db import connection
from django.test import SimpleTestCase, TransactionTestCase

from . import backups_postgres as backup
from .backups import digest
from .test_migracao_postgres import conferir_destino, importar_fixture

ROOT = Path(__file__).resolve().parent.parent


class IntegridadeBackupPostgresTests(SimpleTestCase):
    def setUp(self):
        self.temporario = tempfile.TemporaryDirectory(prefix='backup-postgres-')
        self.addCleanup(self.temporario.cleanup)
        self.root = Path(self.temporario.name)
        self.copia = self.root / 'copia'
        self.copia.mkdir()
        (self.copia / 'media').mkdir()
        (self.copia / 'database.dump').write_bytes(b'PGDMP-ficticio-para-verificar-hashes')
        (self.copia / 'media' / 'imagem.png').write_bytes(b'evidencia-ficticia')
        self.config = {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'nexaltri_test',
                       'HOST': 'banco', 'USER': 'teste', 'PASSWORD': 'ficticia'}
        self.dados = {'postgres_major': 18, 'tabelas': {}, 'sequencias': {},
                      'referencias': ['imagem.png']}
        self.manifesto = {'formato': backup.FORMATO, 'backend': 'postgresql',
            'app_version': backup.VERSION, 'inventario': self.dados,
            'arquivos': {'database.dump': digest(self.copia / 'database.dump'),
                         'media/imagem.png': digest(self.copia / 'media' / 'imagem.png')}}
        self.salvar_manifesto()

    def salvar_manifesto(self):
        (self.copia / 'manifest.json').write_text(json.dumps(self.manifesto), encoding='utf-8')

    def test_exige_escritores_parados_e_recusa_sobrescrita(self):
        with self.assertRaisesRegex(ValueError, 'escritores'):
            backup.criar_backup(self.config, self.root / 'media', self.root / 'novo')
        with self.assertRaisesRegex(ValueError, 'já existe'):
            backup.criar_backup(self.config, self.root / 'media', self.copia, escritores_parados=True)
        with self.assertRaisesRegex(ValueError, 'já existe'):
            backup.restaurar_backup(self.config, self.copia, 'nexaltri_restore_teste', self.copia)
        self.assertEqual((self.copia / 'media' / 'imagem.png').read_bytes(), b'evidencia-ficticia')

    def test_recusa_corrompido_arquivo_extra_e_formato_sqlite(self):
        backup.verificar_backup(self.copia)
        dump = self.copia / 'database.dump'
        original = dump.read_bytes()
        dump.write_bytes(original + b'corrompido')
        with self.assertRaisesRegex(ValueError, 'hash'):
            backup.verificar_backup(self.copia)
        dump.write_bytes(original)
        extra = self.copia / 'extra.txt'
        extra.write_text('extra')
        with self.assertRaisesRegex(ValueError, 'lista de arquivos'):
            backup.verificar_backup(self.copia)
        extra.unlink()
        self.manifesto['backend'] = 'sqlite'
        self.salvar_manifesto()
        with self.assertRaisesRegex(ValueError, 'Formato'):
            backup.verificar_backup(self.copia)

    def test_recusa_anexo_ausente_mesmo_com_manifesto_recalculado(self):
        (self.copia / 'media' / 'imagem.png').unlink()
        del self.manifesto['arquivos']['media/imagem.png']
        self.salvar_manifesto()
        with self.assertRaisesRegex(ValueError, 'referenciado'):
            backup.verificar_backup(self.copia)

    def test_recusa_caminhos_invalidos_e_links(self):
        for nome in ('../fora', '/absoluto', 'pasta/../fora', 'C:/arquivo', 'pasta\\arquivo', 'pasta//arquivo'):
            with self.subTest(nome=nome), self.assertRaises(ValueError):
                backup.validar_nome_arquivo(nome)
        with patch.object(Path, 'is_symlink', return_value=True):
            with self.assertRaisesRegex(ValueError, 'simbólicos'):
                backup.verificar_backup(self.copia)

    def test_recusa_nome_de_banco_do_portal_antes_de_conectar(self):
        with patch.object(backup, 'conectar') as conectar:
            for nome in ('nexaltri_test', 'postgres', 'nexaltri_restore_../teste', 'nexaltri_restore_;DROP DATABASE x'):
                with self.subTest(nome=nome), self.assertRaises(ValueError):
                    backup.restaurar_backup(self.config, self.copia, nome, self.root / 'novo')
        conectar.assert_not_called()

    def test_falha_na_criacao_remove_somente_a_copia_parcial(self):
        media = self.copia / 'media'
        with patch.object(backup, 'inventario', return_value=self.dados), \
                patch.object(backup, 'executar', side_effect=ValueError('Falha simulada.')):
            with self.assertRaisesRegex(ValueError, 'Falha simulada'):
                backup.criar_backup(self.config, media, self.root / 'parcial', escritores_parados=True)
        self.assertFalse((self.root / 'parcial').exists())
        self.assertTrue((media / 'imagem.png').exists())


@skipUnless(connection.vendor == 'postgresql', 'Requer PostgreSQL e ferramentas reais.')
class RecuperacaoPostgresTests(TransactionTestCase):
    def test_cria_copia_recupera_navega_e_preserva_origem_e_destinos_existentes(self):
        conferir_destino()
        config = dict(connection.settings_dict)
        saida = ROOT / 'artifacts' / 'backup-postgresql'
        saida.mkdir(parents=True, exist_ok=True)
        relatorio = {'status': 'em_execucao', 'verificacoes': []}
        bancos_criados = []
        try:
            with tempfile.TemporaryDirectory(prefix='nexaltri-ensaio-') as tmp:
                root = Path(tmp)
                ambiente = os.environ.copy()
                ambiente.update(DJANGO_SETTINGS_MODULE='core.settings_ensaio_sqlite',
                                NEXALTRI_ENSAIO_DIR=tmp)
                origem = subprocess.run([sys.executable, str(ROOT / 'scripts/dados_ensaio_migracao.py')],
                    cwd=ROOT, env=ambiente, capture_output=True, text=True, timeout=120)
                self.assertEqual(origem.returncode, 0, origem.stderr[-3000:])
                importar_fixture(root / 'dados.json')
                media = root / 'origem-media'
                copia = root / 'backup'
                manifesto = backup.criar_backup(config, media, copia, escritores_parados=True)
                esperado = manifesto['inventario']
                banco_novo = 'nexaltri_restore_' + uuid4().hex
                restaurado = backup.restaurar_backup(config, copia, banco_novo, root / 'restaurado')
                bancos_criados.append(banco_novo)
                self.assertEqual(backup.inventario(config), esperado)
                self.assertEqual(backup.inventario(dict(config, NAME=banco_novo)), esperado)
                relatorio['tabelas'] = len(esperado['tabelas'])
                relatorio['registros_sql'] = sum(t['registros'] for t in esperado['tabelas'].values())
                relatorio['arquivos'] = restaurado['arquivos']
                relatorio['verificacoes'].extend([
                    'Dump custom real criado por pg_dump e recuperado por pg_restore',
                    'Todas as tabelas públicas, registros, hashes e sequências iguais',
                    'Arquivos privados e referências de anexos/foto conferidos',
                ])
                env_restaurado = os.environ.copy()
                env_restaurado.update(DJANGO_SETTINGS_MODULE='core.settings_postgres_restore_test',
                    NEXALTRI_RESTORE_DB=banco_novo,
                    NEXALTRI_RESTORE_MEDIA=restaurado['media'],
                    NEXALTRI_RESTORE_REFERENCIAS=str(root / 'referencias.json'))
                navegacao = subprocess.run([sys.executable, str(ROOT / 'scripts/verificar_restauracao_postgres.py')],
                    cwd=ROOT, env=env_restaurado, capture_output=True, text=True, timeout=120)
                self.assertEqual(navegacao.returncode, 0, navegacao.stderr[-4000:])
                self.assertEqual(json.loads(navegacao.stdout)['status'], 'aprovado')
                relatorio['verificacoes'].append(
                    'Login, acesso público/interno, foto, ciclos, relatórios e novos IDs na cópia recuperada')
                estado_restaurado = backup.inventario(dict(config, NAME=banco_novo))
                with self.assertRaisesRegex(ValueError, 'já existe'):
                    backup.restaurar_backup(config, copia, banco_novo, root / 'outro')
                self.assertFalse((root / 'outro').exists())
                self.assertEqual(backup.inventario(dict(config, NAME=banco_novo)), estado_restaurado)
                ruim = root / 'corrompido'
                shutil.copytree(copia, ruim)
                with (ruim / 'database.dump').open('ab') as stream:
                    stream.write(b'CORROMPIDO')
                banco_ruim = 'nexaltri_restore_' + uuid4().hex
                with self.assertRaisesRegex(ValueError, 'hash'):
                    backup.restaurar_backup(config, ruim, banco_ruim, root / 'recusado')
                self.assertFalse((root / 'recusado').exists())
                banco_falha = 'nexaltri_restore_' + uuid4().hex
                with patch.object(backup, 'executar', side_effect=ValueError('Falha injetada no restore.')):
                    with self.assertRaisesRegex(ValueError, 'Falha injetada'):
                        backup.restaurar_backup(config, copia, banco_falha, root / 'falha')
                self.assertFalse((root / 'falha').exists())
                with backup.conectar(config, 'postgres', autocommit=True) as admin:
                    for recusado in (banco_ruim, banco_falha):
                        self.assertIsNone(admin.execute(
                            'SELECT 1 FROM pg_database WHERE datname=%s', (recusado,)).fetchone())
                self.assertEqual(backup.inventario(config), esperado)
                self.assertEqual(backup.verificar_backup(copia), manifesto)
                relatorio['verificacoes'].extend([
                    'Banco existente recusado sem alteração',
                    'Cópia corrompida recusada antes de criar destino',
                    'Falha no pg_restore remove somente banco e pasta novos da tentativa',
                    'Banco de origem, arquivos e backup original preservados',
                ])
                relatorio['status'] = 'aprovado'
        except Exception:
            relatorio['status'] = 'falhou'
            raise
        finally:
            from psycopg import sql
            with backup.conectar(config, 'postgres', autocommit=True) as admin:
                for banco in bancos_criados:
                    admin.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(banco)))
            (saida / 'relatorio.json').write_text(json.dumps(relatorio, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print('Backup PostgreSQL: ' + relatorio['status'] +
                  f"; {relatorio.get('tabelas', 0)} tabelas; {relatorio.get('arquivos', 0)} arquivos.")
