"""Backup lógico PostgreSQL + arquivos privados, com escritores parados.

Recupera somente em banco e diretório novos. Nunca substitui um banco existente.
"""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess

from core.version import VERSION
from .backups import arquivos, digest

FORMATO = 'nexaltri-postgresql-1'
BANCO_NOVO = re.compile(r'nexaltri_restore_[a-z0-9_]{1,40}')


def parametros(config, banco=None):
    if config.get('ENGINE') != 'django.db.backends.postgresql':
        raise ValueError('Este procedimento exige PostgreSQL.')
    resultado = {'dbname': banco or str(config['NAME']),
                 'user': str(config.get('USER', '')),
                 'password': str(config.get('PASSWORD', '')),
                 'host': str(config.get('HOST', '')),
                 'port': str(config.get('PORT') or '5432'), 'connect_timeout': 5}
    if not resultado['dbname'] or not resultado['host'] or not resultado['user']:
        raise ValueError('Configure nome, host e usuário PostgreSQL explicitamente.')
    if any('\x00' in valor for valor in resultado.values() if isinstance(valor, str)):
        raise ValueError('Parâmetro de conexão inválido.')
    return resultado


def conectar(config, banco=None, autocommit=False):
    import psycopg
    return psycopg.connect(**parametros(config, banco), autocommit=autocommit)


def executar(programa, argumentos, config=None):
    ambiente = os.environ.copy()
    if config is not None:
        p = parametros(config)
        for nome in ('PGSERVICE', 'PGSERVICEFILE', 'PGDATABASE', 'PGOPTIONS', 'PGPASSFILE'):
            ambiente.pop(nome, None)
        ambiente.update(PGHOST=p['host'], PGPORT=p['port'], PGUSER=p['user'],
                        PGPASSWORD=p['password'])
    try:
        resultado = subprocess.run([programa, *map(str, argumentos)], env=ambiente,
            capture_output=True, text=True, timeout=300, check=False)
    except (OSError, subprocess.TimeoutExpired) as erro:
        raise ValueError(f'{programa} não está disponível ou excedeu o tempo limite.') from erro
    if resultado.returncode:
        # Credenciais ficam no ambiente, nunca em argumentos, manifesto ou saída.
        raise ValueError(f'{programa} falhou (código {resultado.returncode}).')
    return resultado.stdout


def validar_nome_arquivo(nome):
    if (not isinstance(nome, str) or not nome or '\\' in nome or ':' in nome
            or PurePosixPath(nome).is_absolute()
            or any(parte in ('', '.', '..') for parte in nome.split('/'))):
        raise ValueError('Referência de arquivo inválida.')
    return nome


def caminho_privado(valor):
    path = Path(valor).absolute()
    if path.is_symlink():
        raise ValueError('Links simbólicos não são permitidos.')
    return path


def inventario(config):
    """Compara conteúdo SQL e sequências; não exporta dados pessoais no manifesto."""
    from django.apps import apps
    from django.db.models import FileField
    from psycopg import sql

    tabelas, sequencias, referencias = {}, {}, set()
    with conectar(config) as conn:
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        conn.execute("SET TIME ZONE 'UTC'")
        conn.execute("SET DateStyle TO 'ISO, YMD'")
        major = int(conn.execute('SHOW server_version_num').fetchone()[0]) // 10000
        nomes = [r[0] for r in conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename")]
        for tabela in nomes:
            checksum, total = hashlib.sha256(), 0
            consulta = sql.SQL('SELECT to_jsonb(t)::text FROM {} AS t ORDER BY to_jsonb(t)::text').format(
                sql.Identifier('public', tabela))
            with conn.cursor(name='inventario_backup') as cursor:
                cursor.execute(consulta)
                for (linha,) in cursor:
                    checksum.update(linha.encode('utf-8') + b'\n')
                    total += 1
            tabelas[tabela] = {'registros': total, 'sha256': checksum.hexdigest()}
        nomes_seq = [r[0] for r in conn.execute(
            "SELECT sequencename FROM pg_sequences WHERE schemaname='public' ORDER BY sequencename")]
        for nome in nomes_seq:
            valor, chamada = conn.execute(sql.SQL('SELECT last_value, is_called FROM {}').format(
                sql.Identifier('public', nome))).fetchone()
            sequencias[nome] = {'valor': valor, 'chamada': chamada}
        for modelo in apps.get_models():
            tabela = modelo._meta.db_table
            if modelo._meta.proxy or tabela not in tabelas:
                continue
            for campo in modelo._meta.local_fields:
                if isinstance(campo, FileField):
                    consulta = sql.SQL("SELECT {} FROM {} WHERE {} IS NOT NULL AND {} <> ''").format(
                        sql.Identifier(campo.column), sql.Identifier('public', tabela),
                        sql.Identifier(campo.column), sql.Identifier(campo.column))
                    referencias.update(validar_nome_arquivo(r[0]) for r in conn.execute(consulta))
    return {'postgres_major': major, 'tabelas': tabelas,
            'sequencias': sequencias, 'referencias': sorted(referencias)}


def conferir_referencias(dados, media):
    presentes = {p.relative_to(media).as_posix() for p in arquivos(media)} if media.exists() else set()
    for nome in dados['referencias']:
        validar_nome_arquivo(nome)
        if nome not in presentes:
            raise ValueError('Cópia incompleta: arquivo referenciado no banco está ausente.')


def hashes_media(media):
    return {p.relative_to(media).as_posix(): digest(p) for p in arquivos(media)} if media.exists() else {}


def verificar_backup(origem):
    origem = caminho_privado(origem)
    if not origem.is_dir():
        raise ValueError('Diretório do backup não encontrado.')
    lista = arquivos(origem)
    try:
        manifesto = json.loads((origem / 'manifest.json').read_text(encoding='utf-8'))
    except (OSError, ValueError) as erro:
        raise ValueError('Manifesto ausente ou inválido.') from erro
    if (not isinstance(manifesto, dict) or manifesto.get('formato') != FORMATO
            or manifesto.get('backend') != 'postgresql'
            or not isinstance(manifesto.get('arquivos'), dict)
            or not isinstance(manifesto.get('inventario'), dict)):
        raise ValueError('Formato de backup PostgreSQL inválido.')
    dados = manifesto['inventario']
    if (not isinstance(dados.get('postgres_major'), int)
            or not isinstance(dados.get('tabelas'), dict)
            or not isinstance(dados.get('sequencias'), dict)
            or not isinstance(dados.get('referencias'), list)):
        raise ValueError('Inventário do backup inválido.')
    esperado = manifesto['arquivos']
    if 'database.dump' not in esperado:
        raise ValueError('Dump PostgreSQL ausente do manifesto.')
    for nome, checksum in esperado.items():
        validar_nome_arquivo(nome)
        if (nome != 'database.dump' and not nome.startswith('media/')) or not re.fullmatch(
                r'[0-9a-f]{64}', str(checksum)):
            raise ValueError('Estrutura ou hash do backup inválido.')
    presentes = {p.relative_to(origem).as_posix() for p in lista
                 if p != origem / 'manifest.json'}
    if presentes != set(esperado):
        raise ValueError('A lista de arquivos diverge do manifesto.')
    for nome, checksum in esperado.items():
        if digest(origem / nome) != checksum:
            raise ValueError('Arquivo diverge do hash registrado.')
    with (origem / 'database.dump').open('rb') as stream:
        if stream.read(5) != b'PGDMP':
            raise ValueError('O dump não está no formato custom do PostgreSQL.')
    conferir_referencias(dados, origem / 'media')
    return manifesto


def criar_backup(config, media, destino, *, escritores_parados=False):
    if not escritores_parados:
        raise ValueError('Pare todos os escritores de banco e uploads antes de criar a cópia.')
    parametros(config)
    media, destino = caminho_privado(media), caminho_privado(destino)
    if media.exists() and not media.is_dir():
        raise ValueError('A origem dos arquivos deve ser um diretório.')
    if destino.resolve() == media.resolve() or media.resolve() in destino.resolve().parents:
        raise ValueError('O backup deve ficar fora dos arquivos privados.')
    if destino.exists():
        raise ValueError('O destino já existe; nada foi sobrescrito.')
    dados = inventario(config)
    conferir_referencias(dados, media)
    origem_hashes = hashes_media(media)
    destino.mkdir(mode=0o700, parents=True)
    try:
        dump = destino / 'database.dump'
        executar('pg_dump', ['--format=custom', '--no-owner', '--no-privileges',
                            '--no-password', '--file', dump, '--dbname', config['NAME']], config)
        dump.chmod(0o600)
        (destino / 'media').mkdir(mode=0o700)
        for arquivo in arquivos(media) if media.exists() else []:
            target = destino / 'media' / arquivo.relative_to(media)
            target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            shutil.copyfile(arquivo, target)
            target.chmod(0o600)
        if (dados != inventario(config) or origem_hashes != hashes_media(media)
                or origem_hashes != hashes_media(destino / 'media')):
            raise ValueError('A origem mudou durante a cópia; pare todos os escritores e repita.')
        manifesto = {'formato': FORMATO, 'backend': 'postgresql', 'app_version': VERSION,
            'criado_em': datetime.now(timezone.utc).isoformat(),
            'inventario': dados,
            'arquivos': {p.relative_to(destino).as_posix(): digest(p) for p in arquivos(destino)}}
        path = destino / 'manifest.json'
        path.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        path.chmod(0o600)
        verificar_backup(destino)
        return manifesto
    except Exception:
        shutil.rmtree(destino)
        raise


def restaurar_backup(config, origem, banco_novo, destino):
    if not BANCO_NOVO.fullmatch(banco_novo):
        raise ValueError('Use banco novo com prefixo nexaltri_restore_ e somente letras minúsculas, números ou _.')
    parametros(config)
    origem, destino = caminho_privado(origem), caminho_privado(destino)
    manifesto = verificar_backup(origem)
    if manifesto.get('app_version') != VERSION:
        raise ValueError('Restaure usando a revisão compatível da aplicação antes de atualizar.')
    if destino.exists():
        raise ValueError('O destino já existe; nada foi sobrescrito.')
    if origem.resolve() == destino.resolve() or origem.resolve() in destino.resolve().parents:
        raise ValueError('A restauração deve ficar fora do backup.')
    from psycopg import sql
    criado, pasta_criada = False, False
    with conectar(config, 'postgres', autocommit=True) as admin:
        if admin.execute('SELECT 1 FROM pg_database WHERE datname=%s', (banco_novo,)).fetchone():
            raise ValueError('O banco de destino já existe; nada foi sobrescrito.')
        major = int(admin.execute('SHOW server_version_num').fetchone()[0]) // 10000
        if major != manifesto['inventario']['postgres_major']:
            raise ValueError('Este procedimento exige a mesma versão principal do PostgreSQL.')
        try:
            destino.mkdir(mode=0o700, parents=True)
            pasta_criada = True
            admin.execute(sql.SQL("CREATE DATABASE {} TEMPLATE template0 ENCODING 'UTF8'").format(
                sql.Identifier(banco_novo)))
            criado = True
            config_destino = dict(config, NAME=banco_novo)
            executar('pg_restore', ['--exit-on-error', '--single-transaction', '--no-owner',
                '--no-privileges', '--no-password', '--dbname', banco_novo,
                origem / 'database.dump'], config_destino)
            shutil.copytree(origem / 'media', destino / 'media')
            if inventario(config_destino) != manifesto['inventario']:
                raise ValueError('O banco restaurado diverge do inventário original.')
            conferir_referencias(manifesto['inventario'], destino / 'media')
            if hashes_media(origem / 'media') != hashes_media(destino / 'media'):
                raise ValueError('Os arquivos restaurados divergem da cópia original.')
            return {'banco': banco_novo, 'media': str(destino / 'media'),
                    'tabelas': len(manifesto['inventario']['tabelas']),
                    'arquivos': len(manifesto['arquivos']) - 1}
        except Exception:
            if criado:
                # Somente o banco que este CREATE DATABASE acabou de criar.
                admin.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(banco_novo)))
            if pasta_criada:
                shutil.rmtree(destino)
            raise
