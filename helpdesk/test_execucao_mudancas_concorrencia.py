from concurrent.futures import ThreadPoolExecutor
from queue import Queue
from threading import Barrier
from time import monotonic, sleep
from unittest import skipUnless
from unittest.mock import patch

from django.core.exceptions import ValidationError, PermissionDenied
from django.db import connection, connections, transaction
from django.test import TransactionTestCase

from . import models, test_mudancas as casos
from . import test_execucao_revisoes_mudancas as casos_novos
from .mudancas import avaliar_inicio, transicionar_mudanca, distribuir_mudanca, ConflitoMudanca


@skipUnless(connection.vendor == 'postgresql', 'Requer PostgreSQL com conexões e bloqueios reais.')
class ConcorrenciaExecucaoTests(TransactionTestCase):
    setUp = casos.MudancasTests.setUp
    cadastro = casos.MudancasTests.cadastro
    dados = casos.MudancasTests.dados
    agir = casos.MudancasTests.agir
    aprovar = casos.MudancasTests.aprovar
    iniciar = casos.MudancasTests.iniciar
    retrato = casos_novos.ExecucaoRevisoesTests.retrato

    def test_dois_relatos_informam_somente_uma_gravacao(self):
        self.iniciar()
        pk, versao = self.m.pk, self.m.versao
        barreira = Barrier(2)

        def registrar(texto):
            connections.close_all()
            try:
                ator = models.User.objects.get(pk=self.executor.pk)
                barreira.wait(timeout=8)
                _, mudou = transicionar_mudanca(pk, ator, dict(acao='relato', motivo='Relatos concorrentes',
                    relato_execucao=texto, versao_atual=versao), com_resultado=True)
                return mudou
            except ConflitoMudanca:
                return False
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            resultados = [f.result(timeout=15) for f in [pool.submit(registrar,'Primeiro'),pool.submit(registrar,'Segundo')]]
        self.assertEqual(sorted(resultados),[False,True])
        self.m.refresh_from_db()
        self.assertEqual(self.m.versao,versao+1)
        self.assertEqual(self.m.eventos.filter(acao='relato').count(),1)

    def test_relato_sem_alteracao_revalida_usuario_apos_esperar_lock(self):
        self.iniciar()
        antes = self.retrato()
        fila = Queue()
        pk, versao = self.m.pk, self.m.versao

        def registrar():
            connections.close_all()
            try:
                connections['default'].ensure_connection()
                fila.put(connections['default'].connection.info.backend_pid)
                ator = models.User.objects.get(pk=self.executor.pk)
                transicionar_mudanca(pk,ator,dict(acao='relato',motivo='Relato idêntico',versao_atual=versao),com_resultado=True)
                return 'permitido'
            except PermissionDenied:
                return 'negado'
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                models.User.objects.select_for_update().get(pk=self.executor.pk)
                futuro=pool.submit(registrar)
                self.aguardar_lock(fila.get(timeout=8))
                models.User.objects.filter(pk=self.executor.pk).update(is_active=False)
            self.assertEqual(futuro.result(timeout=15),'negado')
        self.assertEqual(self.retrato(),antes)

    def test_relato_sem_alteracao_e_passagem_nao_inventam_evento(self):
        self.iniciar()
        pk,versao=self.m.pk,self.m.versao
        barreira=Barrier(2)

        def disputar(tipo):
            connections.close_all()
            try:
                ator=models.User.objects.get(pk=self.executor.pk if tipo=='relato' else self.coord.pk)
                barreira.wait(timeout=8)
                if tipo=='relato':
                    _,mudou=transicionar_mudanca(pk,ator,dict(acao='relato',motivo='Sem alteração',versao_atual=versao),com_resultado=True)
                else:
                    _,mudou=distribuir_mudanca(pk,ator,dict(equipe=self.equipe,responsavel=self.membro,
                        motivo='Passagem concorrente',versao_atual=versao))
                return tipo, mudou
            except ConflitoMudanca:
                return tipo,False
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            resultados=dict(f.result(timeout=15) for f in [pool.submit(disputar,'relato'),pool.submit(disputar,'passagem')])
        self.assertEqual(resultados,dict(relato=False,passagem=True))
        self.m.refresh_from_db()
        self.assertEqual((self.m.versao,self.m.responsavel_id),(versao+1,self.membro.pk))
        self.assertEqual(self.m.eventos.filter(acao='relato').count(),0)

    def aguardar_lock(self, pid):
        limite = monotonic() + 8
        while monotonic() < limite:
            with connection.cursor() as cursor:
                cursor.execute('SELECT wait_event_type FROM pg_stat_activity WHERE pid = %s', [pid])
                linha = cursor.fetchone()
            if linha and linha[0] == 'Lock':
                return
            sleep(.01)
        self.fail('A outra conexão não aguardou o bloqueio esperado.')

    def iniciar_em_outra_conexao(self, pk, ator_id, versao, fila):
        connections.close_all()
        try:
            connections['default'].ensure_connection()
            fila.put(connections['default'].connection.info.backend_pid)
            ator = models.User.objects.get(pk=ator_id)
            transicionar_mudanca(pk, ator, dict(acao='iniciar', versao_atual=versao, motivo='Disputa de início'))
            return 'sucesso'
        except (ValidationError, PermissionDenied, ConflitoMudanca) as erro:
            return type(erro).__name__
        finally:
            connections.close_all()

    def test_janela_expira_durante_espera_de_lock_sem_inicio_parcial(self):
        self.aprovar()
        self.assertTrue(avaliar_inicio(self.m, agora=self.m.janela_inicio)['pronto'])
        antes = self.retrato()
        relogio = [self.m.janela_inicio]
        fila = Queue()
        with ThreadPoolExecutor(max_workers=1) as pool, patch('helpdesk.mudancas.timezone.now', side_effect=lambda: relogio[0]):
            with transaction.atomic():
                models.Mudanca.objects.select_for_update().get(pk=self.m.pk)
                futuro = pool.submit(self.iniciar_em_outra_conexao, self.m.pk, self.executor.pk, self.m.versao, fila)
                self.aguardar_lock(fila.get(timeout=8))
                relogio[0] = self.m.janela_fim
            self.assertEqual(futuro.result(timeout=15), 'ValidationError')
        self.assertEqual(self.retrato(), antes)

    def test_aprovador_revogado_enquanto_inicio_aguarda_usuario(self):
        self.aprovar()
        self.assertTrue(avaliar_inicio(self.m, agora=self.m.janela_inicio)['pronto'])
        antes = self.retrato()
        fila = Queue()
        with ThreadPoolExecutor(max_workers=1) as pool, patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio):
            with transaction.atomic():
                models.User.objects.select_for_update().get(pk=self.coord.pk)
                futuro = pool.submit(self.iniciar_em_outra_conexao, self.m.pk, self.executor.pk, self.m.versao, fila)
                self.aguardar_lock(fila.get(timeout=8))
                models.User.objects.filter(pk=self.coord.pk).update(is_active=False)
            self.assertEqual(futuro.result(timeout=15), 'ValidationError')
        self.assertEqual(self.retrato(), antes)

    def test_registro_antigo_e_passagem_disputam_mesma_versao(self):
        self.iniciar()
        pk, versao = self.m.pk, self.m.versao
        barreira = Barrier(2)

        def disputar(tipo):
            connections.close_all()
            try:
                ator = models.User.objects.get(pk=self.executor.pk if tipo == 'relato' else self.coord.pk)
                barreira.wait(timeout=8)
                if tipo == 'relato':
                    transicionar_mudanca(pk, ator, dict(versao_atual=versao, acao='relato',
                        motivo='Registro preparado antes da disputa', relato_execucao='Relato concorrente'))
                else:
                    distribuir_mudanca(pk, ator, dict(versao_atual=versao, equipe=self.equipe,
                        responsavel=self.membro, motivo='Passagem concorrente'))
                return tipo, True
            except ConflitoMudanca:
                return tipo, False
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            resultados = dict(f.result(timeout=15) for f in [pool.submit(disputar, 'relato'), pool.submit(disputar, 'passagem')])
        self.assertEqual(sum(resultados.values()), 1)
        self.m.refresh_from_db()
        self.assertEqual(self.m.versao, versao + 1)
        self.assertEqual(self.m.eventos.count(), versao + 1)
        e = models.ExecucaoMudanca.objects.get(mudanca=self.m)
        self.assertEqual(e.relato_execucao, 'Relato concorrente' if resultados['relato'] else '')
        self.assertEqual(self.m.responsavel_id, self.membro.pk if resultados['passagem'] else self.executor.pk)
        self.assertEqual(e.participantes.count(), 2 if resultados['passagem'] else 1)
