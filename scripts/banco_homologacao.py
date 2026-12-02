"""Armazenamento temporário do roteiro Chromium; não usa dados do portal."""
from contextlib import closing, contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
from uuid import uuid4

from core.runner_postgresql import validar_destino

ORIGEM = re.compile(r'nexaltri_browser_[a-f0-9]{32}')
RESTAURADO = re.compile(r'nexaltri_restore_browser_[a-f0-9]{32}')


def ler_sqlite(banco, consulta, parametros=()):
    with closing(sqlite3.connect(banco.as_uri()+'?mode=ro', uri=True)) as db:
        db.row_factory = sqlite3.Row
        with closing(db.execute(consulta, parametros)) as cursor:
            return [dict(r) for r in cursor.fetchall()]


def retrato_sqlite(banco):
    tabelas = ler_sqlite(banco, "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    return {t['name']: hashlib.sha256(json.dumps(ler_sqlite(banco,
        f'SELECT * FROM "{t["name"]}" ORDER BY rowid'), ensure_ascii=False,
        sort_keys=True).encode()).hexdigest() for t in tabelas}


class SQLiteTemporario:
    def __init__(self, tmp):
        self.origem, self.midia = tmp/'origem.sqlite3', tmp/'media'
        self.informacoes = {'backend': 'sqlite', 'recuperacao_verificada': False}

    def iniciar(self, settings):
        settings.DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': self.origem}}

    ler = staticmethod(ler_sqlite)
    retrato = staticmethod(retrato_sqlite)

    def assinatura(self, banco):
        from helpdesk.backups import digest
        return digest(banco)

    def recuperar(self, destino):
        from helpdesk.backups import criar_backup, restaurar_backup
        criar_backup(self.origem, self.midia, destino/'backup')
        restaurar_backup(destino/'backup', destino/'restaurado')
        self.informacoes['recuperacao_verificada'] = True
        return destino/'restaurado/db.sqlite3', destino/'restaurado/media'

    def limpar(self):
        # Arquivos pertencem ao TemporaryDirectory do processo.
        pass


class PostgresTemporario:
    def __init__(self, tmp, config, modulo):
        validar_destino(config, modulo)
        self.base = dict(config)
        self.origem = 'nexaltri_browser_' + uuid4().hex
        self.restaurado = 'nexaltri_restore_browser_' + uuid4().hex
        self.midia = tmp/'media'
        self.criados = []
        self.informacoes = {'backend': 'postgresql', 'recuperacao_verificada': False,
                            'bancos_temporarios_criados': 0, 'bancos_temporarios_removidos': 0}

    def iniciar(self, settings):
        from helpdesk import backups_postgres as pg
        if not ORIGEM.fullmatch(self.origem):
            raise ValueError('Nome de banco de origem temporária inválido.')
        with pg.conectar(self.base, 'postgres', autocommit=True) as admin:
            # Nome gerado internamente e validado antes de interpolar o identificador.
            admin.execute(f'CREATE DATABASE "{self.origem}" TEMPLATE template0 ENCODING \'UTF8\'')
            # Registrar assim que CREATE tem sucesso, inclusive se fechar a
            # conexão falhar depois. Uma colisão nunca dá posse do banco.
            self.criados.append(self.origem)
            self.informacoes['bancos_temporarios_criados'] += 1
        settings.DATABASES = {'default': self.configuracao(self.origem)}

    def configuracao(self, nome):
        if nome not in self.criados or not (ORIGEM.fullmatch(nome) or RESTAURADO.fullmatch(nome)):
            raise ValueError('O roteiro só acessa os bancos temporários que ele criou.')
        return dict(self.base, NAME=nome)

    def ler(self, banco, consulta, parametros=()):
        config = self.configuracao(banco)
        from helpdesk import backups_postgres as pg
        from psycopg.rows import dict_row
        with pg.conectar(config) as db:
            db.execute('SET TRANSACTION READ ONLY')
            db.execute("SET TIME ZONE 'UTC'")
            with db.cursor(row_factory=dict_row) as cursor:
                cursor.execute(consulta.replace('?', '%s'), parametros)
                return list(cursor.fetchall())

    def retrato(self, banco):
        config = self.configuracao(banco)
        from helpdesk.backups_postgres import inventario
        return inventario(config)

    assinatura = retrato

    def recuperar(self, destino):
        from helpdesk import backups_postgres as pg
        config = self.configuracao(self.origem)
        pg.criar_backup(config, self.midia, destino/'backup', escritores_parados=True)
        dados = pg.restaurar_backup(config, destino/'backup', self.restaurado, destino/'restaurado')
        self.criados.append(self.restaurado)
        self.informacoes.update(recuperacao_verificada=True,
            bancos_temporarios_criados=self.informacoes['bancos_temporarios_criados']+1,
            tabelas_recuperadas=dados['tabelas'], arquivos_recuperados=dados['arquivos'])
        return self.restaurado, Path(dados['media'])

    def limpar(self):
        if not self.criados:
            return
        from helpdesk import backups_postgres as pg
        erros = []
        with pg.conectar(self.base, 'postgres', autocommit=True) as admin:
            for nome in list(reversed(self.criados)):
                self.configuracao(nome)
                try:
                    admin.execute(f'DROP DATABASE "{nome}" WITH (FORCE)')
                except Exception as erro:
                    erros.append(erro)
                else:
                    self.criados.remove(nome)
                    self.informacoes['bancos_temporarios_removidos'] += 1
        if erros:
            raise RuntimeError('Não foi possível remover todos os bancos temporários do roteiro.') from erros[0]


@contextmanager
def ambiente_temporario(tmp, postgresql=False):
    if postgresql:
        if os.environ.get('DJANGO_SETTINGS_MODULE') != 'core.settings_postgres_test':
            raise ValueError('O roteiro PostgreSQL exige core.settings_postgres_test.')
    else:
        os.environ['DJANGO_SETTINGS_MODULE'] = 'core.settings'
    from django.conf import settings
    from django.db import connections
    dados = (PostgresTemporario(tmp, settings.DATABASES['default'], settings.SETTINGS_MODULE)
             if postgresql else SQLiteTemporario(tmp))
    try:
        dados.iniciar(settings)
        # Imports do framework podem ter preparado o ConnectionHandler antes da
        # troca de settings. Reapontar também sua configuração, sem abrir o banco.
        conexao = connections['default']
        esperado = 'postgresql' if postgresql else 'sqlite'
        if conexao.vendor != esperado:
            raise ValueError('Inicie o roteiro em um processo novo com o perfil correto.')
        conexao.close()
        conexao.settings_dict.update(settings.DATABASES['default'])
        if conexao.settings_dict['NAME'] != dados.origem:
            raise ValueError('A conexão não aponta para a origem temporária do roteiro.')
        yield dados
    finally:
        connections.close_all()
        dados.limpar()
