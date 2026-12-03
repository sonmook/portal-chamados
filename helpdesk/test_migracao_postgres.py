"""Ensaio real SQLite → PostgreSQL, somente no banco temporário da suíte."""
from contextlib import contextmanager
import datetime
from io import BytesIO, StringIO
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest import skipUnless
from zipfile import ZipFile

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.core.management import call_command
from django.db import connection, transaction
from django.db.models.signals import m2m_changed
from django.test import Client, SimpleTestCase, TransactionTestCase, override_settings
from django.urls import reverse

from scripts.dados_ensaio_migracao import EncoderPreciso, exportar, modelos, normalizar
from .backups import arquivos, digest
from .models import Chamado, CicloAtendimento, Comentario, PreferenciaListaChamados
from .signals import permissoes

ROOT = Path(__file__).resolve().parent.parent


def conferir_destino():
    if connection.vendor != 'postgresql':
        raise ValueError('A importação do ensaio exige PostgreSQL temporário.')
    with connection.cursor() as cursor:
        cursor.execute('SELECT current_database()')
        nome = cursor.fetchone()[0]
    if nome != 'test_nexaltri_test':
        raise ValueError('A importação só é permitida em test_nexaltri_test.')


@contextmanager
def sem_auditoria_de_importacao():
    # m2m_changed não recebe raw=True. Reconstituir um vínculo não é nova edição.
    senders = (User.groups.through, User.user_permissions.through)
    desconectados = [s for s in senders if m2m_changed.disconnect(permissoes, sender=s)]
    try:
        yield
    finally:
        for sender in desconectados:
            m2m_changed.connect(permissoes, sender=sender)


def importar_fixture(caminho):
    conferir_destino()
    with transaction.atomic(), sem_auditoria_de_importacao():
        # Apenas o banco temporário criado pelo Django; schema/migrações preservados.
        tabelas = [t for t in connection.introspection.table_names() if t != 'django_migrations']
        with connection.cursor() as cursor:
            cursor.execute('TRUNCATE {} RESTART IDENTITY RESTRICT'.format(
                ', '.join(connection.ops.quote_name(t) for t in tabelas)))
        ContentType.objects.clear_cache()
        call_command('loaddata', str(caminho), verbosity=0, stdout=StringIO())
        connection.check_constraints()
    ContentType.objects.clear_cache()


class SerializacaoEnsaioTests(SimpleTestCase):
    def test_mantem_microssegundos_e_a_ordem_de_listas_json(self):
        instante = datetime.datetime(2026, 12, 1, 12, 34, 56, 123457,
                                    tzinfo=datetime.timezone.utc)
        self.assertIn('.123457', json.dumps(instante, cls=EncoderPreciso))
        item = [{'model': 'helpdesk.preferencialistachamados', 'pk': 1,
                 'fields': {'usuario': 1, 'ordem': ['status', 'ticket']}}]
        self.assertEqual(normalizar(json.dumps(item))[0]['fields']['ordem'], ['status', 'ticket'])

    def test_recusa_importacao_fora_do_postgres_antes_de_ler_arquivo(self):
        from unittest.mock import patch
        with patch(__name__ + '.connection') as banco:
            banco.vendor = 'sqlite'
            with self.assertRaisesRegex(ValueError, 'PostgreSQL temporário'):
                importar_fixture(Path('arquivo-que-nao-deve-ser-lido.json'))

    def test_recusa_banco_do_portal_antes_de_truncar_qualquer_tabela(self):
        from unittest.mock import MagicMock, patch
        banco = MagicMock(vendor='postgresql')
        cursor = banco.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = ('nexaltri_test',)
        with patch(__name__ + '.connection', banco):
            with self.assertRaisesRegex(ValueError, 'só é permitida em test_nexaltri_test'):
                importar_fixture(Path('arquivo-que-nao-deve-ser-lido.json'))
        self.assertEqual(cursor.execute.call_count, 1)


@skipUnless(connection.vendor == 'postgresql', 'Requer PostgreSQL real.')
class MigracaoPostgresTests(TransactionTestCase):
    def test_importa_origem_ficticia_confere_todos_os_modelos_e_navega(self):
        conferir_destino()
        saida = Path(os.environ.get('NEXALTRI_ENSAIO_RELATORIO_DIR',
                                    ROOT / 'artifacts' / 'ensaio-migracao'))
        saida.mkdir(parents=True, exist_ok=True)
        relatorio = {'status': 'em_execucao', 'origem': 'sqlite_ficticio',
                     'destino': 'postgresql_temporario', 'verificacoes': []}
        try:
            with tempfile.TemporaryDirectory(prefix='nexaltri-ensaio-') as tmp:
                origem = Path(tmp)
                ambiente = os.environ.copy()
                ambiente.update(DJANGO_SETTINGS_MODULE='core.settings_ensaio_sqlite',
                                NEXALTRI_ENSAIO_DIR=tmp, PYTHONDONTWRITEBYTECODE='1')
                processo = subprocess.run([sys.executable, str(ROOT / 'scripts/dados_ensaio_migracao.py')],
                    env=ambiente, cwd=ROOT, capture_output=True, text=True, timeout=120)
                self.assertEqual(processo.returncode, 0, processo.stderr[-4000:])
                resumo = json.loads(processo.stdout)
                origem_hash = resumo['origem_sha256']
                dados = (origem / 'dados.json').read_text(encoding='utf-8')
                refs = json.loads((origem / 'referencias.json').read_text(encoding='utf-8'))
                antes = normalizar(dados)
                importar_fixture(origem / 'dados.json')
                depois = normalizar(exportar())
                self.assertEqual(antes, depois, 'Dados ou relacionamentos divergem após importar.')
                relatorio['modelos'] = {
                    m._meta.label_lower: sum(r['model'] == m._meta.label_lower for r in antes)
                    for m in modelos()}
                relatorio['registros'] = len(antes)
                relatorio['dados_sha256'] = hashlib.sha256(
                    json.dumps(antes, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
                relatorio['verificacoes'].append('IDs, campos, relacionamentos e M2M de todos os modelos iguais')
                relatorio['verificacoes'].append('Datas com microssegundos e listas JSON preservadas')
                media_origem, media_destino = origem / 'origem-media', origem / 'destino-media'
                shutil.copytree(media_origem, media_destino)
                hashes = lambda pasta: {p.relative_to(pasta).as_posix(): digest(p) for p in arquivos(pasta)}
                self.assertEqual(hashes(media_origem), hashes(media_destino))
                relatorio['arquivos'] = len(hashes(media_origem))
                with override_settings(MEDIA_ROOT=media_destino):
                    self.conferir_funcionalidade(refs)
                self.assertEqual(digest(origem / 'origem.sqlite3'), origem_hash)
                relatorio['verificacoes'].extend([
                    'Arquivos, anexos públicos, anexos internos e foto preservados',
                    'Login local, grupos, permissões e vínculos sociais preservados',
                    'Solicitante e usuário alheio não recebem conteúdo interno',
                    'Dois ciclos, indicadores, CSV e Excel consultados após importar',
                    'Novos usuários, chamados, comentários e ciclos sem colisão de IDs',
                    'Origem SQLite e arquivos permanecem inalterados',
                ])
                self.assertEqual(hashes(media_origem), hashes(media_destino))
            relatorio['status'] = 'aprovado'
        except Exception:
            relatorio['status'] = 'falhou'
            raise
        finally:
            (saida / 'relatorio.json').write_text(
                json.dumps(relatorio, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print('Ensaio SQLite → PostgreSQL: ' + relatorio['status'] +
                  f"; {relatorio.get('registros', 0)} registros; {relatorio.get('arquivos', 0)} arquivos.")

    def conferir_funcionalidade(self, refs):
        senha = 'Ensaio-ficticio-784!'
        cliente = Client()
        self.assertTrue(cliente.login(username='ensaio.solicitante', password=senha))
        detalhe = reverse('detalhes_chamado', args=[refs['ativo']])
        resposta = cliente.get(detalhe)
        self.assertEqual(resposta.status_code, 200)
        self.assertNotContains(resposta, 'ENSAIO-SINTOMA-PRB-PRIVADO')
        self.assertEqual(cliente.get(reverse('detalhe_problema', args=[refs['problema']])).status_code, 404)
        mud_url = reverse('detalhe_mudanca', args=[refs['mudanca']])
        self.assertEqual(cliente.get(mud_url).status_code, 404)
        self.assertNotContains(resposta, 'ENSAIO-PLANO-MUD-PRIVADO')
        self.assertNotContains(resposta, 'ENSAIO-NOTA-INTERNA-PRIVADA')
        anexo_interno = reverse('baixar_anexo_comentario', args=[refs['ativo'], refs['interno']])
        self.assertEqual(cliente.get(anexo_interno).status_code, 404)
        publico = cliente.get(reverse('baixar_anexo', args=[refs['ativo']]))
        self.assertEqual(publico.status_code, 200)
        self.assertTrue(b''.join(publico.streaming_content).startswith(b'\x89PNG'))
        publico.close()
        cliente.logout()
        self.assertTrue(cliente.login(username='ensaio.tecnico', password=senha))
        tecnico = User.objects.get(username='ensaio.tecnico')
        self.assertTrue(tecnico.groups.filter(name='[ENSAIO] Consulta').exists())
        self.assertTrue(tecnico.has_perm('helpdesk.view_chamado'))
        foto = cliente.get(reverse('foto_perfil', args=[tecnico.pk]))
        self.assertEqual(foto.status_code, 200)
        foto.close()
        from allauth.socialaccount.models import SocialAccount
        self.assertEqual(SocialAccount.objects.get(uid='ensaio-001').user.username, 'ensaio.solicitante')
        resposta = cliente.get(detalhe)
        self.assertContains(resposta, 'ENSAIO-NOTA-INTERNA-PRIVADA')
        privado = cliente.get(anexo_interno)
        self.assertEqual(privado.status_code, 200)
        self.assertTrue(b''.join(privado.streaming_content).startswith(b'%PDF'))
        privado.close()
        from .colunas import COLUNAS
        self.assertEqual(PreferenciaListaChamados.objects.get(usuario=tecnico).ordem,
                         list(reversed(COLUNAS)))
        self.assertEqual(Chamado.objects.get(pk=refs['ativo']).data_criacao.microsecond, 123457)
        from .models import Problema, CicloProblema
        prb_url = reverse('detalhe_problema', args=[refs['problema']])
        self.assertContains(cliente.get(prb_url), 'ENSAIO-NOTA-PRB-PRIVADA')
        prb = Problema.objects.get(pk=refs['problema'])
        self.assertEqual(list(prb.ciclos.order_by('numero').values_list('solucao', flat=True)), ['Solução PRB ciclo 1', 'Solução PRB ciclo 2'])
        self.assertEqual((prb.vinculos_chamados.count(), prb.vinculos_ativos.count()), (2, 2))
        from .models import Mudanca
        mud = Mudanca.objects.get(pk=refs['mudanca'])
        self.assertContains(cliente.get(mud_url), 'ENSAIO-NOTA-MUD-PRIVADA')
        self.assertEqual(mud.estado, 'concluida')
        self.assertEqual(list(mud.revisoes.order_by('numero').values_list('situacao', flat=True)), ['invalidada', 'aprovada'])
        self.assertEqual(mud.revisoes.filter(decisao__resultado='aprovada').count(), 2)
        self.assertEqual(mud.execucao.participantes.count(), 2)
        self.assertEqual((mud.vinculos_problemas.count(), mud.vinculos_ativos.count()), (1, 1))
        for estado in ('revertida', 'falhou'):
            final = Mudanca.objects.get(pk=refs['mudanca_'+estado])
            self.assertEqual(final.execucao.resultado, estado)
            self.assertTrue(final.execucao.relato_reversao)
        self.assertEqual(list(CicloAtendimento.objects.filter(chamado_id=refs['concluido'])
                              .order_by('numero').values_list('numero', flat=True)), [1, 2])
        cliente.logout()
        self.assertTrue(cliente.login(username='ensaio.alheio', password=senha))
        self.assertEqual(cliente.get(detalhe).status_code, 404)
        self.assertEqual(cliente.get(prb_url).status_code, 404)
        self.assertEqual(cliente.get(mud_url).status_code, 404)
        self.assertEqual(cliente.get(anexo_interno).status_code, 404)
        cliente.logout()
        self.assertTrue(cliente.login(username='ensaio.admin', password=senha))
        self.assertEqual(cliente.get(reverse('indicadores_administracao')).status_code, 200)
        self.assertEqual(cliente.get(reverse('exportar_problemas')).status_code, 200)
        csv = cliente.get(reverse('exportar_indicadores_csv'), {'periodo': 'sempre'})
        self.assertEqual(csv.status_code, 200)
        self.assertIn('Dois ciclos', csv.content.decode('utf-8-sig'))
        excel = cliente.get(reverse('exportar_indicadores_excel'), {'periodo': 'sempre'})
        self.assertEqual(excel.status_code, 200)
        with ZipFile(BytesIO(excel.content)) as livro:
            self.assertIsNone(livro.testzip())
        max_usuario = User.objects.order_by('-pk').first().pk
        novo = User.objects.create_user('ensaio.apos-importacao')
        self.assertGreater(novo.pk, max_usuario)
        max_chamado = Chamado.objects.order_by('-pk').first().pk
        antigo = Chamado.objects.get(pk=refs['ativo'])
        chamado = Chamado.objects.create(titulo='[ENSAIO] Após importar', descricao='Fixture',
            solicitante=novo, tecnico=tecnico, equipe=antigo.equipe, status='Em Andamento')
        self.assertGreater(chamado.pk, max_chamado)
        max_comentario = Comentario.objects.order_by('-pk').first().pk
        comentario = Comentario.objects.create(chamado=chamado, autor=tecnico, texto='Novo registro.')
        self.assertGreater(comentario.pk, max_comentario)
        max_ciclo = CicloAtendimento.objects.order_by('-pk').first().pk
        from .atendimento import alterar_situacao
        alterar_situacao(chamado, tecnico, 'Resolvido', 'Conclusão após importar.')
        self.assertGreater(CicloAtendimento.objects.get(chamado=chamado).pk, max_ciclo)
        from .problemas import criar_problema, transicionar_problema, registrar_nota, vincular_problema
        from .models import NotaProblema, EventoProblema, VinculoProblemaChamado, VinculoProblemaAtivo, Ativo
        max_prb = Problema.objects.order_by('-pk').first().pk
        max_evento_prb = EventoProblema.objects.order_by('-pk').first().pk
        novo_prb = criar_problema(User.objects.get(username='ensaio.admin'), dict(titulo='[ENSAIO] PRB após importar',
            descricao='Nova investigação fictícia.', sintoma='Falha fictícia.', impacto='', prioridade='Normal',
            equipe=antigo.equipe, responsavel=tecnico, versao_atual=0))
        self.assertGreater(novo_prb.pk, max_prb)
        self.assertGreater(novo_prb.eventos.get().pk, max_evento_prb)
        def dados_prb(**extras):
            novo_prb.refresh_from_db()
            return {'versao_atual': novo_prb.versao, **extras}
        max_nota = NotaProblema.objects.order_by('-pk').first().pk
        registrar_nota(novo_prb.pk, tecnico, dados_prb(texto='Nota após importar/restaurar.'))
        self.assertGreater(novo_prb.notas.get().pk, max_nota)
        max_vinculo_chamado = VinculoProblemaChamado.objects.order_by('-pk').first().pk
        vincular_problema(novo_prb.pk, tecnico, dados_prb(motivo='Vínculo após importar/restaurar.'), 'chamado', chamado.pk)
        self.assertGreater(novo_prb.vinculos_chamados.get().pk, max_vinculo_chamado)
        max_vinculo_ativo = VinculoProblemaAtivo.objects.order_by('-pk').first().pk
        bem = Ativo.objects.filter(equipe=antigo.equipe).exclude(status='baixado').first()
        vincular_problema(novo_prb.pk, tecnico, dados_prb(motivo='Ativo após importar/restaurar.'), 'ativo', bem.pk)
        self.assertGreater(novo_prb.vinculos_ativos.get().pk, max_vinculo_ativo)
        max_ciclo_prb = CicloProblema.objects.order_by('-pk').first().pk
        transicionar_problema(novo_prb.pk, tecnico, dados_prb(destino='cancelado', motivo='Somente ensaio de sequência.'))
        self.assertGreater(CicloProblema.objects.get(problema=novo_prb).pk, max_ciclo_prb)
        from scripts.dados_mudancas import preparar_mudancas
        novos_modelos = [m for m in modelos() if m.__name__.endswith('Mudanca') or m.__name__ == 'Mudanca'
            or m.__name__.startswith('VinculoMudanca')]
        self.assertEqual(len(novos_modelos), 9)
        maximos = {m: m.objects.order_by('-pk').first().pk for m in novos_modelos}
        preparar_mudancas(User.objects.get(username='ensaio.admin'), tecnico, antigo.equipe, novo_prb, bem, 'restaurada')
        for modelo, maximo in maximos.items():
            self.assertGreater(modelo.objects.order_by('-pk').first().pk, maximo, modelo._meta.label)
