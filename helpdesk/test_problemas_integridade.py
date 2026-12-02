from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import skipUnless

from django.contrib.auth.models import User
from django.db import connection, connections, IntegrityError, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase
from django.utils import timezone

from .models import Problema, Equipe, IntegranteEquipe, Chamado, Ativo, LocalAtivo, CicloProblema
from .problemas import (criar_problema, editar_problema, transicionar_problema,
    distribuir_problema, vincular_problema, registrar_nota, ConflitoProblema)
from .test_helpers import restaurar_migracoes_atuais


class MigracaoProblemasTests(TransactionTestCase):
    def tearDown(self):
        restaurar_migracoes_atuais()
        super().tearDown()

    def test_aditiva_preserva_todos_legados_sem_inferir_problemas(self):
        anterior, atual = ('helpdesk', '0031_inventario_ativos'), ('helpdesk', '0032_problemas_prb')
        executor = MigrationExecutor(connection)
        executor.migrate([anterior])
        apps = executor.loader.project_state([anterior]).apps
        usuario = apps.get_model('auth', 'User').objects.create(username='legado-prb')
        equipe = apps.get_model('helpdesk', 'Equipe').objects.create(nome='Equipe legada PRB')
        local = apps.get_model('helpdesk', 'LocalAtivo').objects.create(nome='Local legado', chave_nome='local legado')
        ativo = apps.get_model('helpdesk', 'Ativo').objects.create(patrimonio='LEGADO-PRB', patrimonio_chave='legado-prb',
            nome='Ativo legado', busca_chave='ativo legado', equipe_id=equipe.pk, local_id=local.pk)
        ticket = apps.get_model('helpdesk', 'Chamado').objects.create(titulo='Problema recorrente no texto legado',
            descricao='Não deve gerar PRB por inferência.', solicitante_id=usuario.pk, equipe_id=equipe.pk, ativo_id=ativo.pk)
        ciclo = apps.get_model('helpdesk', 'CicloAtendimento').objects.create(chamado_id=ticket.pk, numero=1,
            equipe_id=equipe.pk, prioridade='Normal', status='Resolvido', data_criacao=timezone.now(),
            data_atualizacao=timezone.now(), sintoma='Sintoma legado', solucao='Solução anterior', ativo_id=ativo.pk)
        antes = {nome: list(apps.get_model('helpdesk', nome).objects.order_by('pk').values())
            for nome in ('Chamado', 'Ativo', 'CicloAtendimento')}
        executor = MigrationExecutor(connection)
        executor.migrate([atual])
        apps = executor.loader.project_state([atual]).apps
        for nome, esperado in antes.items():
            self.assertEqual(list(apps.get_model('helpdesk', nome).objects.order_by('pk').values()), esperado)
        self.assertEqual(apps.get_model('helpdesk', 'CicloAtendimento').objects.get(pk=ciclo.pk).solucao, 'Solução anterior')
        for nome in ('Problema', 'NotaProblema', 'EventoProblema', 'CicloProblema', 'VinculoProblemaChamado', 'VinculoProblemaAtivo'):
            self.assertEqual(apps.get_model('helpdesk', nome).objects.count(), 0)


@skipUnless(connection.vendor == 'postgresql', 'Requer PostgreSQL para disputar locks entre conexões reais.')
class ConcorrenciaProblemasTests(TransactionTestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('admin-concorrencia-prb', password=None)
        self.tecnico = User.objects.create_user('ti-concorrencia-prb', is_staff=True)
        self.equipe = Equipe.objects.create(nome='Origem concorrente PRB')
        self.destino = Equipe.objects.create(nome='Destino concorrente PRB')
        IntegranteEquipe.objects.create(equipe=self.equipe, usuario=self.tecnico)
        self.problema = criar_problema(self.admin, {'titulo': 'Investigação concorrente', 'descricao': 'Fictícia',
            'sintoma': 'Falha', 'impacto': '', 'prioridade': 'Normal', 'equipe': self.equipe,
            'responsavel': self.tecnico, 'versao_atual': 0})

    def disputar(self, operacoes):
        barreira = Barrier(2, timeout=10)
        def executar(operacao):
            connections.close_all()
            try:
                # Limita a espera e transforma um deadlock/lock abandonado em falha do teste.
                with connection.cursor() as cursor:
                    cursor.execute("SET lock_timeout = '8s'")
                barreira.wait()
                try:
                    operacao()
                    return 'aceito'
                except ConflitoProblema:
                    return 'conflito'
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as executor:
            resultados = [f.result(timeout=15) for f in [executor.submit(executar, o) for o in operacoes]]
        self.assertCountEqual(resultados, ['aceito', 'conflito'])

    def test_edicao_tem_uma_vencedora_sem_perda_de_dados(self):
        dados = {'titulo': 'Primeira versão', 'descricao': 'Fictícia', 'sintoma': 'Falha', 'impacto': '',
            'prioridade': 'Normal', 'versao_atual': 1}
        self.disputar([lambda: editar_problema(self.problema.pk, self.admin, dados),
            lambda: editar_problema(self.problema.pk, self.admin, dados | {'titulo': 'Segunda versão'})])
        self.problema.refresh_from_db()
        self.assertIn(self.problema.titulo, ('Primeira versão', 'Segunda versão'))
        self.assertEqual((self.problema.versao, self.problema.eventos.count()), (2, 2))

    def test_duas_resolucoes_preservam_um_resultado(self):
        transicionar_problema(self.problema.pk, self.admin, {'versao_atual': 1, 'destino': 'investigacao', 'motivo': 'Iniciar'})
        editar_problema(self.problema.pk, self.admin, {'versao_atual': 2, 'diagnostico': 'Diagnóstico', 'contorno': '',
            'causa_raiz': 'Causa comprovada', 'causa_confirmada': True, 'solucao': 'Correção', 'validacao': 'Verificada'}, investigacao=True)
        dados = {'versao_atual': 3, 'destino': 'resolvido', 'motivo': 'Validado'}
        self.disputar([lambda: transicionar_problema(self.problema.pk, self.admin, dados),
            lambda: transicionar_problema(self.problema.pk, self.admin, dados)])
        self.assertEqual(CicloProblema.objects.filter(problema=self.problema).count(), 1)
        self.assertEqual(self.problema.eventos.filter(acao='resolvido').count(), 1)

    def test_dois_vinculos_criam_um_par_e_um_evento(self):
        ticket = Chamado.objects.create(titulo='Chamado concorrente', descricao='Fictício', solicitante=self.admin, equipe=self.equipe)
        dados = {'versao_atual': 1, 'motivo': 'Referência concorrente'}
        self.disputar([lambda: vincular_problema(self.problema.pk, self.admin, dados, 'chamado', ticket.pk),
            lambda: vincular_problema(self.problema.pk, self.admin, dados, 'chamado', ticket.pk)])
        self.assertEqual(self.problema.vinculos_chamados.count(), 1)
        self.assertEqual(self.problema.eventos.filter(acao='vinc_chamado').count(), 1)

    def test_transferencia_disputa_nota_sem_deadlock_e_sem_gravacao_na_equipe_antiga(self):
        dados = {'versao_atual': 1, 'equipe': self.destino, 'responsavel': None, 'motivo': 'Transferência concorrente'}
        self.disputar([lambda: distribuir_problema(self.problema.pk, self.admin, dados),
            lambda: registrar_nota(self.problema.pk, self.tecnico, {'versao_atual': 1, 'texto': 'Nota concorrente'})])
        self.problema.refresh_from_db()
        self.assertEqual(self.problema.versao, 2)
        self.assertEqual(self.problema.eventos.count(), 2)
