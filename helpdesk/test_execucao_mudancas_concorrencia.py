from concurrent.futures import ThreadPoolExecutor
from queue import Queue
from threading import Barrier
from time import monotonic, sleep
from unittest import skipUnless
from unittest.mock import patch

from django.core.exceptions import ValidationError, PermissionDenied
from django.db import connection, connections, transaction
from django.test import TransactionTestCase, Client
from django.urls import reverse
from django.utils import timezone

from . import models, test_mudancas as casos
from . import test_execucao_revisoes_mudancas as casos_novos
from .mudancas import PLANO, avaliar_inicio, transicionar_mudanca, distribuir_mudanca, ConflitoMudanca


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

    def plano_http(self, titulo):
        valores = {c:getattr(self.m,c) for c in PLANO}
        for c in ('janela_inicio','janela_fim'):
            valores[c] = timezone.localtime(valores[c]).strftime('%Y-%m-%dT%H:%M')
        return dict(**{**valores,'titulo':titulo},versao_atual=self.m.versao,intencao='salvar')

    def editar_http_conexao(self, dados, fila=None, barreira=None):
        connections.close_all()
        try:
            cliente = Client()
            cliente.force_login(models.User.objects.get(pk=self.criador.pk))
            connections['default'].ensure_connection()
            if fila is not None:
                fila.put(connections['default'].connection.info.backend_pid)
            if barreira is not None:
                barreira.wait(timeout=8)
            r = cliente.post(reverse('editar_mudanca',args=[self.m.pk]),dados)
            resultado = dict(status=r.status_code)
            if r.status_code == 409:
                resultado.update(rascunho=r.context['form']['titulo'].value(),
                    versao_recebida=int(r.context['form']['versao_atual'].value()),
                    titulo_salvo=r.context['plano_salvo']['mudanca'].titulo,
                    comparacao_titulo=next(l for l in r.context['plano_salvo']['comparacao']['linhas'] if l['campo']=='titulo'),
                    pode_editar=r.context['plano_salvo']['pode_editar'])
            else:
                resultado['apresenta_versao_salva']='Versão atual salva' in r.content.decode('utf-8')
            return resultado
        finally:
            connections.close_all()

    def test_edicoes_http_concorrentes_preservam_rascunho_e_versao_do_perdedor(self):
        versao, eventos = self.m.versao,self.m.eventos.count()
        barreira = Barrier(2)
        dados = [self.plano_http('Primeira aba'),self.plano_http('Segunda aba')]
        with ThreadPoolExecutor(max_workers=2) as pool:
            futuros=[pool.submit(self.editar_http_conexao,d,None,barreira) for d in dados]
            resultados=[f.result(timeout=20) for f in futuros]
        self.assertEqual(sorted(r['status'] for r in resultados),[302,409])
        self.m.refresh_from_db()
        perdedor=next(r for r in resultados if r['status']==409)
        self.assertNotEqual(perdedor['rascunho'],self.m.titulo)
        self.assertEqual(perdedor['titulo_salvo'],self.m.titulo)
        self.assertEqual(perdedor['comparacao_titulo']['situacao'],'diferente')
        self.assertEqual(perdedor['comparacao_titulo']['salvo'],self.m.titulo)
        self.assertEqual(perdedor['comparacao_titulo']['enviado'],perdedor['rascunho'])
        self.assertEqual(perdedor['versao_recebida'],versao)
        self.assertEqual((self.m.versao,self.m.eventos.count()),(versao+1,eventos+1))

    def test_edicao_que_aguarda_submissao_conserva_rascunho_somente_consulta(self):
        dados = self.plano_http('Rascunho antes da submissão')
        fila=Queue()
        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                models.Equipe.objects.select_for_update().get(pk=self.equipe.pk)
                futuro=pool.submit(self.editar_http_conexao,dados,fila)
                self.aguardar_lock(fila.get(timeout=8))
                self.agir('submeter')
            r=futuro.result(timeout=20)
        self.assertEqual((r['status'],r['rascunho'],r['pode_editar']),(409,dados['titulo'],False))
        self.m.refresh_from_db()
        self.assertEqual(self.m.estado,'aprovacao')
        self.assertEqual(self.m.eventos.filter(acao='planejamento').count(),0)

    def test_edicao_perde_acesso_durante_espera_sem_mostrar_dados_salvos(self):
        dados=self.plano_http('Rascunho sem acesso posterior')
        antes=self.retrato()
        fila=Queue()
        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                models.Equipe.objects.select_for_update().get(pk=self.equipe.pk)
                futuro=pool.submit(self.editar_http_conexao,dados,fila)
                self.aguardar_lock(fila.get(timeout=8))
                models.IntegranteEquipe.objects.filter(equipe=self.equipe,usuario=self.criador).delete()
            r=futuro.result(timeout=20)
        self.assertIn(r['status'],(403,404))
        self.assertFalse(r['apresenta_versao_salva'])
        self.assertEqual(self.retrato(),antes)

    def test_aceite_revalida_elegibilidade_apos_aguardar_usuario(self):
        self.iniciar()
        self.agir('validar',self.executor,relato_execucao='Execução fictícia',validacao='Validação fictícia')
        antes=self.retrato()
        fila=Queue()
        pk,versao=self.m.pk,self.m.versao

        def aceitar():
            connections.close_all()
            try:
                ator=models.User.objects.get(pk=self.coord.pk)
                connections['default'].ensure_connection()
                fila.put(connections['default'].connection.info.backend_pid)
                transicionar_mudanca(pk,ator,dict(versao_atual=versao,acao='concluir',
                    motivo='Aceite após espera',resultado_confirmado=True))
                return 'sucesso'
            except (PermissionDenied,ValidationError,ConflitoMudanca) as erro:
                return type(erro).__name__
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                models.User.objects.select_for_update().get(pk=self.coord.pk)
                futuro=pool.submit(aceitar)
                self.aguardar_lock(fila.get(timeout=8))
                models.User.objects.filter(pk=self.coord.pk).update(is_active=False)
            self.assertEqual(futuro.result(timeout=20),'PermissionDenied')
        self.assertEqual(self.retrato(),antes)

    def test_aceite_e_inicio_de_reversao_disputam_participacao_e_versao(self):
        self.iniciar()
        self.agir('validar',self.executor,relato_execucao='Execução fictícia',validacao='Validação fictícia')
        pk,versao=self.m.pk,self.m.versao
        barreira=Barrier(2)

        def disputar(acao):
            connections.close_all()
            try:
                ator=models.User.objects.get(pk=self.coord.pk)
                barreira.wait(timeout=8)
                transicionar_mudanca(pk,ator,dict(versao_atual=versao,acao=acao,
                    motivo='Aceite e reversão concorrentes',resultado_confirmado=True))
                return acao,True
            except ConflitoMudanca:
                return acao,False
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            resultados=dict(f.result(timeout=20) for f in [pool.submit(disputar,a) for a in ('concluir','reverter')])
        self.assertEqual(sum(resultados.values()),1)
        self.m.refresh_from_db()
        self.assertEqual(self.m.versao,versao+1)
        self.assertEqual(self.m.estado,'concluida' if resultados['concluir'] else 'reversao')
        e=models.ExecucaoMudanca.objects.get(mudanca=self.m)
        self.assertEqual(e.participantes.filter(usuario=self.coord).exists(),resultados['reverter'])

    def test_duas_retomadas_http_so_registram_um_retorno(self):
        self.agir('submeter')
        self.agir('reprovar',self.coord)
        versao,eventos=self.m.versao,self.m.eventos.count()
        revisao=self.m.revisao_atual_id
        barreira=Barrier(2)

        def retornar(pk):
            connections.close_all()
            try:
                cliente=Client()
                cliente.force_login(models.User.objects.get(pk=pk))
                barreira.wait(timeout=8)
                return cliente.post(reverse('acao_mudanca',args=[self.m.pk]),dict(
                    acao='replanejar',motivo='Retorno concorrente',versao_atual=versao,intencao='registrar_acao')).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            futuros=[pool.submit(retornar,u.pk) for u in (self.criador,self.executor)]
            self.assertEqual(sorted(f.result(timeout=20) for f in futuros),[302,409])
        self.m.refresh_from_db()
        self.assertEqual((self.m.estado,self.m.versao,self.m.eventos.count()),('planejamento',versao+1,eventos+1))
        self.assertTrue(models.DecisaoMudanca.objects.filter(revisao_id=revisao,resultado='reprovada').exists())

    def test_transferencias_http_concorrentes_nao_repetem_gravacao_ou_acesso(self):
        versao,eventos=self.m.versao,self.m.eventos.count()
        barreira=Barrier(2)

        def transferir():
            connections.close_all()
            try:
                cliente=Client()
                cliente.force_login(models.User.objects.get(pk=self.coord.pk))
                barreira.wait(timeout=8)
                r=cliente.post(reverse('distribuir_mudanca',args=[self.m.pk]),dict(
                    equipe=self.destino.pk,responsavel=self.outro.pk,motivo='Transferência concorrente',
                    versao_atual=versao,intencao='salvar'))
                return r.status_code,r.get('Location','')
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            futuros=[pool.submit(transferir) for _ in range(2)]
            resultados=[f.result(timeout=20) for f in futuros]
        self.assertEqual(sum(status==302 for status,_ in resultados),1)
        self.assertTrue(all(status in (302,403,404,409) for status,_ in resultados))
        self.assertEqual(next(url for status,url in resultados if status==302),reverse('listar_mudancas'))
        self.m.refresh_from_db()
        self.assertEqual((self.m.equipe_id,self.m.versao,self.m.eventos.count()),(self.destino.pk,versao+1,eventos+1))

    def test_retomada_revalida_acesso_apos_aguardar_equipe(self):
        self.agir('submeter')
        self.agir('reprovar',self.coord)
        versao,eventos=self.m.versao,self.m.eventos.count()
        fila=Queue()

        def retornar():
            connections.close_all()
            try:
                cliente=Client()
                cliente.force_login(models.User.objects.get(pk=self.criador.pk))
                connections['default'].ensure_connection()
                fila.put(connections['default'].connection.info.backend_pid)
                return cliente.post(reverse('acao_mudanca',args=[self.m.pk]),dict(
                    acao='replanejar',motivo='Retorno após espera',versao_atual=versao,intencao='registrar_acao')).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                models.Equipe.objects.select_for_update().get(pk=self.equipe.pk)
                futuro=pool.submit(retornar)
                self.aguardar_lock(fila.get(timeout=8))
                models.IntegranteEquipe.objects.filter(equipe=self.equipe,usuario=self.criador).delete()
            self.assertIn(futuro.result(timeout=20),(403,404))
        self.m.refresh_from_db()
        self.assertEqual((self.m.estado,self.m.versao,self.m.eventos.count()),('reprovada',versao,eventos))
