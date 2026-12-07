from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import skipUnless
from unittest.mock import patch

from django.db import connection, connections
from django.db import transaction
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase
from django.test import Client
from django.urls import reverse

from .models import DecisaoMudanca, ExecucaoMudanca
from .mudancas import editar_mudanca, transicionar_mudanca, vincular_mudanca, distribuir_mudanca, avaliar_prontidao, ConflitoMudanca
from .test_helpers import restaurar_migracoes_atuais
from . import test_mudancas as casos


class MigracaoMudancasTests(TransactionTestCase):
    def tearDown(self):
        restaurar_migracoes_atuais()
        super().tearDown()

    def test_aditiva_preserva_legados_sem_inferir_mudancas(self):
        anterior, atual = ('helpdesk', '0032_problemas_prb'), ('helpdesk', '0033_gestao_mudancas')
        executor = MigrationExecutor(connection)
        executor.migrate([anterior])
        apps = executor.loader.project_state([anterior]).apps
        usuario = apps.get_model('auth', 'User').objects.create(username='legado-mud')
        equipe = apps.get_model('helpdesk', 'Equipe').objects.create(nome='Equipe legada MUD')
        apps.get_model('helpdesk', 'Problema').objects.create(titulo='Mudança no texto legado',
            descricao='Não inferir intervenção.', sintoma='Legado', equipe_id=equipe.pk, criado_por_id=usuario.pk)
        apps.get_model('helpdesk', 'Chamado').objects.create(titulo='Atendimento legado',
            descricao='Preservado', solicitante_id=usuario.pk, equipe_id=equipe.pk)
        nomes = ('Problema', 'Chamado', 'Ativo', 'CicloAtendimento', 'CicloProblema', 'Notificacao')
        antes = {n: list(apps.get_model('helpdesk', n).objects.order_by('pk').values()) for n in nomes}
        executor = MigrationExecutor(connection)
        executor.migrate([atual])
        apps = executor.loader.project_state([atual]).apps
        for nome, esperado in antes.items():
            self.assertEqual(list(apps.get_model('helpdesk', nome).objects.order_by('pk').values()), esperado)
        for nome in ('Mudanca', 'RevisaoMudanca', 'DecisaoMudanca', 'ExecucaoMudanca',
                'ParticipanteExecucaoMudanca', 'NotaMudanca', 'EventoMudanca',
                'VinculoMudancaProblema', 'VinculoMudancaAtivo'):
            self.assertEqual(apps.get_model('helpdesk', nome).objects.count(), 0)


@skipUnless(connection.vendor == 'postgresql', 'Requer PostgreSQL com conexões e locks reais.')
class ConcorrenciaMudancasTests(TransactionTestCase):
    cadastro = casos.MudancasTests.cadastro
    dados = casos.MudancasTests.dados
    agir = casos.MudancasTests.agir
    aprovar = casos.MudancasTests.aprovar
    iniciar = casos.MudancasTests.iniciar

    def setUp(self):
        casos.MudancasTests.setUp(self)

    def test_prontidao_nao_reserva_aprovador_revogado_em_outra_conexao(self):
        from .models import Mudanca
        Mudanca.objects.filter(pk=self.m.pk).update(criado_por=self.admin, autores_plano=[self.admin.pk])
        self.m.refresh_from_db()
        self.assertTrue(avaliar_prontidao(self.m)['pronto'])
        def revogar():
            connections.close_all()
            try:
                with transaction.atomic():
                    User.objects.select_for_update().get(pk=self.coord.pk)
                    User.objects.filter(pk=self.coord.pk).update(is_active=False)
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(revogar).result(timeout=15)
        versao, eventos = self.m.versao, self.m.eventos.count()
        with self.assertRaisesMessage(ValidationError, 'aprovador independente'):
            self.agir('submeter', self.admin)
        self.m.refresh_from_db()
        self.assertEqual((self.m.versao, self.m.eventos.count()), (versao, eventos))
        self.assertFalse(self.m.revisoes.exists())

    def test_prontidao_revalida_referencia_transferida_em_outra_conexao(self):
        from .models import Ativo
        self.m, _ = vincular_mudanca(self.m.pk, self.criador, self.dados(motivo='Referência fictícia'), 'ativo', self.ativo.pk)
        self.assertTrue(avaliar_prontidao(self.m)['pronto'])
        def transferir():
            connections.close_all()
            try:
                with transaction.atomic():
                    Ativo.objects.select_for_update().get(pk=self.ativo.pk)
                    Ativo.objects.filter(pk=self.ativo.pk).update(equipe=self.destino)
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(transferir).result(timeout=15)
        versao, eventos = self.m.versao, self.m.eventos.count()
        with self.assertRaisesMessage(ValidationError, 'Referências mudaram'):
            self.agir('submeter')
        self.m.refresh_from_db()
        self.assertEqual((self.m.versao, self.m.eventos.count()), (versao, eventos))
        self.assertFalse(self.m.revisoes.exists())

    def disputar(self, operacoes, esperado=('aceito', 'conflito')):
        barreira = Barrier(2, timeout=10)
        def executar(operacao):
            connections.close_all()
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SET lock_timeout = '8s'")
                barreira.wait()
                try:
                    operacao()
                    return 'aceito'
                except ConflitoMudanca:
                    return 'conflito'
                except ValidationError:
                    return 'bloqueado'
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool:
            futuros = [pool.submit(executar, o) for o in operacoes]
            self.assertCountEqual([f.result(timeout=15) for f in futuros], esperado)

    def test_edicoes_nao_perdem_plano(self):
        dados = self.dados(titulo='Primeiro plano')
        self.disputar([lambda: editar_mudanca(self.m.pk, self.criador, dados),
            lambda: editar_mudanca(self.m.pk, self.criador, dados | {'titulo': 'Segundo plano'})])
        self.m.refresh_from_db()
        self.assertIn(self.m.titulo, ('Primeiro plano', 'Segundo plano'))
        self.assertEqual((self.m.versao, self.m.eventos.count()), (2, 2))

    def test_aprovacao_disputa_reprovacao(self):
        self.agir('submeter')
        dados = self.dados(acao='aprovar', motivo='Decisão concorrente')
        self.disputar([lambda: transicionar_mudanca(self.m.pk, self.coord, dados),
            lambda: transicionar_mudanca(self.m.pk, self.admin, dados | {'acao': 'reprovar'})])
        self.m.refresh_from_db()
        self.assertEqual(DecisaoMudanca.objects.filter(revisao=self.m.revisao_atual).count(), 1)
        self.assertEqual(self.m.estado, self.m.revisao_atual.decisao.resultado)

    def test_dois_inicios_preservam_execucao_unica(self):
        self.aprovar()
        dados = self.dados(acao='iniciar', motivo='Execução concorrente')
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio):
            self.disputar([lambda: transicionar_mudanca(self.m.pk, self.executor, dados),
                lambda: transicionar_mudanca(self.m.pk, self.executor, dados)])
        self.assertEqual(ExecucaoMudanca.objects.filter(mudanca=self.m).count(), 1)
        self.assertEqual(self.m.eventos.filter(acao='iniciar').count(), 1)

    def test_vinculo_disputado_nao_duplica(self):
        dados = self.dados(motivo='Referência concorrente')
        self.disputar([lambda: vincular_mudanca(self.m.pk, self.criador, dados, 'problema', self.prb.pk),
            lambda: vincular_mudanca(self.m.pk, self.criador, dados, 'problema', self.prb.pk)])
        self.assertEqual(self.m.vinculos_problemas.count(), 1)
        self.assertEqual(self.m.eventos.filter(acao='vinc_problema').count(), 1)

    def test_atribuicao_disputa_desativacao_sem_executor_inativo(self):
        from .user_security import bloquear_administradores, validar_pendencias
        dados = self.dados(equipe=self.equipe, responsavel=self.membro, motivo='Passagem concorrente')
        @transaction.atomic
        def desativar():
            bloquear_administradores()
            usuario = User.objects.select_for_update().get(pk=self.membro.pk)
            validar_pendencias(usuario.pk, False, usuario.is_staff)
            usuario.is_active = False
            usuario.save(update_fields=['is_active'])
        self.disputar([lambda: distribuir_mudanca(self.m.pk, self.coord, dados), desativar], ('aceito', 'bloqueado'))
        self.m.refresh_from_db()
        self.assertTrue(self.m.responsavel.is_active)
        self.assertLessEqual(self.m.eventos.filter(acao='responsabilidade').count(), 1)

    def test_transferencia_disputa_edicao(self):
        dados = self.dados(equipe=self.destino, responsavel=self.outro, motivo='Transferência concorrente')
        self.disputar([lambda: distribuir_mudanca(self.m.pk, self.admin, dados),
            lambda: editar_mudanca(self.m.pk, self.criador, {'versao_atual': dados['versao_atual'], 'titulo': 'Plano concorrente'})])
        self.m.refresh_from_db()
        self.assertEqual(self.m.versao, 2)
        self.assertEqual(self.m.eventos.count(), 2)

    def _usuarios_compartilhados(self):
        # O administrador é criado depois do técnico, para que ordenar todos
        # por PK seja diferente de bloquear primeiro os administradores.
        admin_tardio = User.objects.create_superuser('mud.admin.tardio', password=None)
        distribuir_mudanca(self.m.pk, self.admin, self.dados(equipe=self.equipe,
            responsavel=self.membro, motivo='Preparar executor compartilhado'))
        return admin_tardio

    def test_edicao_de_equipe_distinta_compartilha_usuarios_sem_deadlock(self):
        from .models import IntegranteEquipe
        admin_tardio = self._usuarios_compartilhados()
        IntegranteEquipe.objects.create(equipe=self.destino, usuario=self.membro)
        IntegranteEquipe.objects.create(equipe=self.destino, usuario=admin_tardio, coordenador=True)
        cliente = Client(); cliente.force_login(admin_tardio)
        dados = self.dados(titulo='Plano concorrente entre módulos')
        def equipe():
            r = cliente.post(reverse('editar_equipe', args=[self.destino.pk]), {
                'nome': 'Destino atualizado', 'descricao': '', 'ativa': 'on',
                'versao_atual': self.destino.versao,
                'integrantes': [self.membro.pk, admin_tardio.pk], 'coordenadores': [admin_tardio.pk]})
            self.assertEqual(r.status_code, 302)
        self.disputar([lambda: editar_mudanca(self.m.pk, self.membro, dados), equipe], ('aceito', 'aceito'))

    def test_edicao_de_ativo_em_outra_equipe_compartilha_usuarios_sem_deadlock(self):
        from .models import Ativo
        from .ativos import CAMPOS, salvar_ativo
        admin_tardio = self._usuarios_compartilhados()
        bem = Ativo.objects.create(patrimonio='MUD-CONCORRENTE', nome='Reserva',
            local=self.local, equipe=self.destino, responsavel=self.membro)
        ativo_dados = {c: getattr(bem, c) for c in CAMPOS}
        ativo_dados.update(nome='Reserva atualizada', versao_atual=bem.versao, motivo='Atualização concorrente')
        dados = self.dados(titulo='Plano concorrente com inventário')
        self.disputar([lambda: editar_mudanca(self.m.pk, self.membro, dados),
            lambda: salvar_ativo(admin_tardio, ativo_dados, bem.pk)], ('aceito', 'aceito'))
