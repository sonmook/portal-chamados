import csv
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from threading import Barrier
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.auth.models import User
from django.db import IntegrityError, connection, connections, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse

from .models import CategoriaFechamento, Chamado, CicloAtendimento, Comentario, Equipe, IntegranteEquipe, RegistroAuditoria
from .test_helpers import dados_fechamento, dados_situacao, restaurar_migracoes_atuais
from .test_relatorio_excel import Livro


class FechamentoEstruturadoTests(TestCase):
    def setUp(self):
        self.cliente = User.objects.create_user('cliente-fechamento')
        self.tecnico = User.objects.create_user('tecnico-fechamento', is_staff=True)
        self.admin = User.objects.create_superuser('admin-fechamento', password=None)
        self.equipe = Equipe.objects.get(triagem_padrao=True)
        IntegranteEquipe.objects.create(equipe=self.equipe, usuario=self.tecnico)
        self.ticket = Chamado.objects.create(titulo='Falha fictícia', descricao='Descrição pública',
            solicitante=self.cliente, tecnico=self.tecnico, equipe=self.equipe)
        self.url = reverse('fechar_chamado', args=[self.ticket.pk])
        self.detalhe = reverse('detalhes_chamado', args=[self.ticket.pk])
        self.dados = {**dados_fechamento(self.ticket), 'sintoma': 'SINTOMA-RESTRITO-482',
            'diagnostico': 'DIAGNOSTICO-RESTRITO-482', 'causa_confirmada': True,
            'resolucao': 'Procedimento público validado.'}
        self.categoria = CategoriaFechamento.objects.get(pk=self.dados['categoria_fechamento'])
        self.client.force_login(self.tecnico)

    def fechar(self, **extra):
        return self.client.post(self.url, self.dados | extra)

    def test_guarda_dados_e_solucao_no_resultado_do_ciclo(self):
        self.assertEqual(self.fechar().status_code, 302)
        ciclo = self.ticket.ciclos_concluidos.get()
        self.assertEqual(ciclo.categoria_fechamento_nome, self.categoria.nome)
        self.assertEqual(ciclo.categoria_fechamento_id, self.categoria.pk)
        self.assertEqual(ciclo.sintoma, self.dados['sintoma'])
        self.assertEqual(ciclo.diagnostico, self.dados['diagnostico'])
        self.assertTrue(ciclo.causa_confirmada)
        self.assertEqual(ciclo.solucao, self.dados['resolucao'])
        self.assertIn(ciclo.solucao, Comentario.objects.get(chamado=self.ticket).texto)

    def test_campos_obrigatorios_recusados_sem_transicao_parcial(self):
        for campo in ('categoria_fechamento', 'sintoma', 'resolucao'):
            with self.subTest(campo=campo):
                self.assertEqual(self.fechar(**{campo: '   '}).status_code, 400)
                self.ticket.refresh_from_db()
                self.assertEqual(self.ticket.status, 'Aberto')
                self.assertFalse(self.ticket.ciclos_concluidos.exists())
                self.assertFalse(self.ticket.comentarios.exists())

    def test_causa_confirmada_exige_diagnostico_e_preserva_preenchimento(self):
        r = self.fechar(diagnostico='   ')
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, self.dados['sintoma'], status_code=400)
        self.assertIn('diagnostico', r.context['resolucao_form'].errors)
        self.assertFalse(self.ticket.ciclos_concluidos.exists())

    def test_causa_desconhecida_nao_impede_solucao(self):
        self.assertEqual(self.fechar(diagnostico='', causa_confirmada=False).status_code, 302)
        ciclo = self.ticket.ciclos_concluidos.get()
        self.assertEqual(ciclo.causa_legivel, 'Não confirmada')
        self.assertEqual(ciclo.diagnostico, '')

    def test_limites_dos_textos_nao_sao_truncados_silenciosamente(self):
        for campo, limite in (('sintoma', 1000), ('diagnostico', 4000), ('resolucao', 10000)):
            with self.subTest(campo=campo):
                self.assertEqual(self.fechar(**{campo: 'x'*(limite+1)}).status_code, 400)
                self.assertFalse(self.ticket.ciclos_concluidos.exists())

    def test_categoria_inativa_ou_inexistente_recusada(self):
        self.categoria.ativa = False
        self.categoria.save()
        for pk in (self.categoria.pk, 999999):
            with self.subTest(pk=pk):
                self.assertEqual(self.fechar(categoria_fechamento=pk).status_code, 400)
        self.assertFalse(self.ticket.ciclos_concluidos.exists())

    def test_revalida_categoria_apos_validar_o_formulario(self):
        from .forms import ResolucaoForm
        original = ResolucaoForm.is_valid
        def desativar(form):
            valido = original(form)
            CategoriaFechamento.objects.filter(pk=self.categoria.pk).update(ativa=False)
            return valido
        with patch.object(ResolucaoForm, 'is_valid', desativar):
            self.assertEqual(self.fechar().status_code, 400)
        self.assertFalse(self.ticket.ciclos_concluidos.exists())

    def test_solicitante_ve_solucao_sem_campos_tecnicos(self):
        self.fechar()
        for usuario, interno in ((self.cliente, False), (self.tecnico, True), (self.admin, True)):
            self.client.force_login(usuario)
            r = self.client.get(self.detalhe)
            self.assertContains(r, self.dados['resolucao'])
            for valor in (self.dados['sintoma'], self.dados['diagnostico']):
                if interno:
                    self.assertContains(r, valor)
                else:
                    self.assertNotContains(r, valor)

    def test_solicitante_tecnico_fora_da_equipe_nao_herda_acesso_interno(self):
        self.fechar()
        User.objects.filter(pk=self.cliente.pk).update(is_staff=True)
        self.cliente.refresh_from_db()
        self.client.force_login(self.cliente)
        self.assertNotContains(self.client.get(self.detalhe), self.dados['diagnostico'])

    def test_campos_escapados_no_historico(self):
        texto = '<script>alert("teste")</script>'
        self.assertEqual(self.fechar(sintoma=texto).status_code, 302)
        r = self.client.get(self.detalhe)
        self.assertNotContains(r, texto)
        self.assertContains(r, '&lt;script&gt;')

    def test_notificacao_e_auditoria_nao_copiam_conteudo_tecnico(self):
        self.fechar()
        auditoria = RegistroAuditoria.objects.filter(objeto='helpdesk.cicloatendimento').get()
        self.assertNotIn(self.dados['diagnostico'], str(auditoria.alteracoes))
        self.assertEqual(auditoria.alteracoes['diagnostico'], {'alterado': True})
        from .models import Notificacao
        for aviso in Notificacao.objects.filter(chamado=self.ticket):
            self.assertNotIn(self.dados['diagnostico'], str(aviso.__dict__))

    def test_falha_posterior_desfaz_conclusao_resultado_e_comentario(self):
        with patch('helpdesk.views.notificar_resolucao', side_effect=RuntimeError('Falha fictícia')):
            with self.assertRaises(RuntimeError):
                self.fechar()
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, 'Aberto')
        self.assertFalse(self.ticket.ciclos_concluidos.exists())
        self.assertFalse(self.ticket.comentarios.exists())

    def test_envio_duplicado_nao_duplica_resultados(self):
        self.assertEqual(self.fechar().status_code, 302)
        self.assertEqual(self.fechar().status_code, 403)
        self.assertEqual(self.ticket.ciclos_concluidos.count(), 1)
        self.assertEqual(self.ticket.comentarios.count(), 1)

    def test_reabertura_e_tela_antiga_preservam_primeiro_resultado(self):
        self.fechar()
        primeiro = self.ticket.ciclos_concluidos.values().get()
        self.client.force_login(self.cliente)
        self.assertEqual(self.client.post(reverse('reabrir_chamado', args=[self.ticket.pk]),
            {**dados_situacao(self.ticket), 'motivo_reabertura': 'Retorno do sintoma.'}).status_code, 302)
        self.client.force_login(self.tecnico)
        self.assertEqual(self.fechar().status_code, 409)
        self.assertEqual(self.ticket.ciclos_concluidos.values().get(), primeiro)
        self.dados.update(dados_situacao(self.ticket))
        self.assertEqual(self.fechar(sintoma='Segundo sintoma.', causa_confirmada=False).status_code, 302)
        self.assertEqual(self.ticket.ciclos_concluidos.count(), 2)
        self.assertEqual(CicloAtendimento.objects.filter(pk=primeiro['id']).values().get(), primeiro)

    def test_renomear_desativar_preserva_categoria_historica(self):
        self.fechar()
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(reverse('editar_categoria_fechamento', args=[self.categoria.pk]),
            {'nome': 'Nome futuro do catálogo', 'versao_atual': 0}).status_code, 302)
        ciclo = self.ticket.ciclos_concluidos.get()
        self.assertEqual(ciclo.categoria_fechamento_nome, self.categoria.nome)
        self.assertContains(self.client.get(self.detalhe), self.categoria.nome)

    def test_catalogo_somente_admin_e_edicao_antiga_recusada(self):
        lista = reverse('gerenciar_categorias_fechamento')
        edicao = reverse('editar_categoria_fechamento', args=[self.categoria.pk])
        for usuario in (self.cliente, self.tecnico):
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(lista).status_code, 403)
            self.assertEqual(self.client.post(edicao, {'nome': 'Intrusão', 'versao_atual': 0}).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(edicao, {'nome': 'Nome atualizado', 'ativa': True, 'versao_atual': 0}).status_code, 302)
        self.assertEqual(self.client.post(edicao, {'nome': 'Tela antiga', 'versao_atual': 0}).status_code, 409)
        self.categoria.refresh_from_db()
        self.assertEqual(self.categoria.nome, 'Nome atualizado')
        self.assertTrue(self.categoria.ativa)

    def test_categoria_duplicada_sem_diferenca_de_caixa_recusada(self):
        self.client.force_login(self.admin)
        r = self.client.post(reverse('criar_categoria_fechamento'),
            {'nome': self.categoria.nome.upper(), 'ativa': True, 'versao_atual': 0})
        self.assertTrue(r.context['form'].errors)
        self.assertEqual(CategoriaFechamento.objects.filter(nome__iexact=self.categoria.nome).count(), 1)

    def test_filtros_tela_csv_excel_e_campos_literais(self):
        sintoma = '=1+1'
        self.fechar(sintoma=sintoma)
        self.client.force_login(self.admin)
        filtros = {'periodo': 'sempre', 'categoria_fechamento': self.categoria.pk, 'causa': 'confirmada'}
        r = self.client.get(reverse('indicadores_administracao'), filtros)
        self.assertEqual(r.context['resumo']['resolvidos'], 1)
        self.assertEqual(r.context['fechamentos'][0]['categoria_fechamento_nome'], self.categoria.nome)
        csv_r = self.client.get(reverse('exportar_indicadores_csv'), filtros)
        linhas = list(csv.DictReader(StringIO(csv_r.content.decode('utf-8-sig')), delimiter=';'))
        self.assertEqual(len(linhas), 1)
        self.assertEqual(linhas[0]['Sintoma'], '\t'+sintoma)
        self.assertEqual(linhas[0]['Diagnóstico'], self.dados['diagnostico'])
        livro = Livro(self.client.get(reverse('exportar_indicadores_excel'), filtros).content)
        celulas = livro.celulas(3)
        self.assertEqual(celulas['M9'], self.categoria.nome)
        self.assertEqual(celulas['N9'], sintoma)
        self.assertEqual(celulas['O9'], self.dados['diagnostico'])
        self.assertEqual(celulas['P9'], 'Confirmada')
        self.assertEqual(celulas['Q9'], self.dados['resolucao'])
        self.assertEqual(livro.tabela('Resolucoes').get('ref'), 'B8:Q9')
        self.assertEqual(livro.tabela('Resolucoes').find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}tableColumns').get('count'), '16')
        r = self.client.get(reverse('indicadores_administracao'), filtros | {'causa': 'nao_confirmada'})
        self.assertEqual(r.context['resumo']['resolvidos'], 0)
        # As aberturas e a fila mantêm seus próprios critérios.
        self.assertEqual(r.context['resumo']['criados'], 1)

    def test_causa_confirmada_sem_diagnostico_recusada_pelo_banco(self):
        self.fechar()
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.ticket.ciclos_concluidos.update(diagnostico='')

    def test_categoria_preenchida_exige_resultado_completo_no_banco(self):
        self.fechar()
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.ticket.ciclos_concluidos.update(sintoma='')

    def test_catalogo_e_conclusao_exigem_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        self.assertEqual(client.post(reverse('criar_categoria_fechamento'),
            {'nome': 'Sem CSRF', 'ativa': True, 'versao_atual': 0}).status_code, 403)
        client.force_login(self.tecnico)
        self.assertEqual(client.post(self.url, self.dados).status_code, 403)
        self.assertFalse(self.ticket.ciclos_concluidos.exists())
        self.assertFalse(CategoriaFechamento.objects.filter(nome='Sem CSRF').exists())

    def test_sem_registro_separa_legado_de_causa_nao_confirmada(self):
        self.fechar(causa_confirmada=False)
        novo = self.ticket.ciclos_concluidos.get()
        legado = Chamado.objects.create(titulo='Histórico legado', descricao='Fixture',
            solicitante=self.cliente, equipe=self.equipe, status='Resolvido')
        CicloAtendimento.objects.create(chamado=legado, numero=1, equipe=self.equipe,
            prioridade='Normal', status='Resolvido', data_criacao=novo.data_criacao,
            data_atualizacao=novo.data_atualizacao, data_fechamento=novo.data_fechamento)
        self.client.force_login(self.admin)
        for causa, esperado in (('sem_registro', legado.pk), ('nao_confirmada', self.ticket.pk)):
            r = self.client.get(reverse('indicadores_administracao'), {'periodo': 'sempre', 'causa': causa})
            self.assertEqual(r.context['resumo']['resolvidos'], 1)
            self.assertEqual(list(r.context['pagina'].object_list)[0].chamado_id, esperado)


class MigracaoFechamentoTests(TransactionTestCase):
    def tearDown(self):
        restaurar_migracoes_atuais()
        super().tearDown()

    def test_legados_ganham_campos_vazios_sem_diagnostico_inventado(self):
        anterior, atual = ('helpdesk', '0029_notas_internas'), ('helpdesk', '0030_fechamento_estruturado')
        executor = MigrationExecutor(connection)
        executor.migrate([anterior])
        apps = executor.loader.project_state([anterior]).apps
        user = apps.get_model('auth', 'User').objects.create(username='legado-fechamento')
        equipe = apps.get_model('helpdesk', 'Equipe').objects.first()
        if not equipe:
            equipe = apps.get_model('helpdesk', 'Equipe').objects.create(nome='Triagem legado', ativa=True, triagem_padrao=True)
        from django.utils import timezone
        agora = timezone.now()
        ticket = apps.get_model('helpdesk', 'Chamado').objects.create(titulo='Legado', descricao='Fixture',
            solicitante_id=user.pk, equipe_id=equipe.pk, status='Resolvido')
        ciclo = apps.get_model('helpdesk', 'CicloAtendimento').objects.create(chamado_id=ticket.pk, numero=1,
            equipe_id=equipe.pk, prioridade='Normal', status='Resolvido', data_criacao=agora, data_atualizacao=agora)
        executor = MigrationExecutor(connection)
        executor.migrate([atual])
        apps = executor.loader.project_state([atual]).apps
        novo = apps.get_model('helpdesk', 'CicloAtendimento').objects.get(pk=ciclo.pk)
        self.assertIsNone(novo.categoria_fechamento_id)
        self.assertEqual((novo.sintoma, novo.diagnostico, novo.solucao), ('', '', ''))
        self.assertFalse(novo.causa_confirmada)
        self.assertEqual(apps.get_model('helpdesk', 'CategoriaFechamento').objects.count(), 5)


@skipUnless(connection.vendor == 'postgresql', 'Requer PostgreSQL para validar locks entre conexões.')
class ConcorrenciaFechamentoPostgresTests(TransactionTestCase):
    def test_dois_posts_criam_uma_conclusao_um_resultado_uma_solucao(self):
        equipe, _ = Equipe.objects.get_or_create(triagem_padrao=True, defaults={'nome': 'Triagem fechamento'})
        user = User.objects.create_user('pg-fechamento', is_staff=True)
        IntegranteEquipe.objects.create(equipe=equipe, usuario=user)
        ticket = Chamado.objects.create(titulo='Disputa fictícia', descricao='Fixture', solicitante=user,
            tecnico=user, equipe=equipe)
        dados = dados_fechamento(ticket) | {'resolucao': 'Solução única.'}
        url, pk = reverse('fechar_chamado', args=[ticket.pk]), user.pk
        barreira = Barrier(2)
        def disputar():
            try:
                client = Client()
                client.force_login(User.objects.get(pk=pk))
                barreira.wait(timeout=15)
                return client.post(url, dados).status_code
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(disputar) for _ in range(2)]
            resultados = [f.result(timeout=30) for f in futures]
        self.assertCountEqual(resultados, [302, 403])
        self.assertEqual(CicloAtendimento.objects.filter(chamado=ticket).count(), 1)
        self.assertEqual(Comentario.objects.filter(chamado=ticket).count(), 1)
