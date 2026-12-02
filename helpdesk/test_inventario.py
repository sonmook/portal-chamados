import csv
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from threading import Barrier
from unittest import skipUnless
from unittest.mock import patch

from django.contrib import admin
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db import connection, connections
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .ativos import salvar_ativo
from .inventario import AtivoForm, VinculoAtivoForm
from .models import (Ativo, LocalAtivo, HistoricoAtivo, HistoricoAtivoChamado,
    Chamado, CicloAtendimento, Equipe, IntegranteEquipe, RegistroAuditoria)
from .test_helpers import dados_fechamento, dados_situacao, restaurar_migracoes_atuais


class InventarioTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('admin-inventario', password=None)
        self.cliente = User.objects.create_user('responsavel-uso')
        self.tecnico = User.objects.create_user('ti-inventario', is_staff=True)
        self.outro = User.objects.create_user('ti-outra', is_staff=True)
        self.equipe = Equipe.objects.get(triagem_padrao=True)
        self.destino = Equipe.objects.create(nome='Equipe restrita B')
        IntegranteEquipe.objects.create(equipe=self.equipe, usuario=self.tecnico)
        IntegranteEquipe.objects.create(equipe=self.destino, usuario=self.outro)
        self.local = LocalAtivo.objects.create(nome='Escritório A')
        self.novo_local = LocalAtivo.objects.create(nome='Escritório B')
        self.dados = dict(patrimonio='TI-0001', nome='Notebook de testes', tipo='notebook', fabricante='Fabricante',
            modelo='Modelo', numero_serie='SERIE-PRIVADA', status='em_uso', local=self.local.pk,
            equipe=self.equipe.pk, responsavel=self.cliente.pk, observacoes='NOTA-INTERNA-DO-ATIVO', versao_atual=0)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(reverse('criar_ativo'), self.dados).status_code, 302)
        self.ativo = Ativo.objects.get(patrimonio='TI-0001')
        self.ticket = Chamado.objects.create(titulo='Falha no equipamento', descricao='Pública',
            solicitante=self.cliente, tecnico=self.tecnico, equipe=self.equipe)
        self.editar = reverse('editar_ativo', args=[self.ativo.pk])
        self.detalhe = reverse('detalhe_ativo', args=[self.ativo.pk])
        self.vinculo = reverse('vincular_ativo_chamado', args=[self.ticket.pk])
        self.detalhe_chamado = reverse('detalhes_chamado', args=[self.ticket.pk])

    def vincular(self, ativo=None, **extras):
        self.ticket.refresh_from_db()
        self.client.force_login(self.tecnico)
        dados = dict(ativo=self.ativo.pk if ativo is None else ativo, motivo='Equipamento atendido.',
            versao_ativo=self.ticket.versao_ativo, **dados_situacao(self.ticket))
        return self.client.post(self.vinculo, dados | extras)

    def test_cadastro_tem_historico_e_auditoria_sem_textos_privados(self):
        evento = self.ativo.historico.get()
        self.assertEqual(evento.autor, self.admin)
        self.assertEqual(evento.versao, 0)
        self.assertEqual(evento.alteracoes['responsavel']['depois']['nome'], self.cliente.username)
        log = RegistroAuditoria.objects.get(objeto='helpdesk.ativo', objeto_id=self.ativo.pk)
        self.assertEqual(log.alteracoes['numero_serie'], {'alterado': True})
        self.assertNotIn(self.dados['numero_serie'], str(log.alteracoes))

    def test_mover_preserva_valores_e_exige_motivo(self):
        self.assertEqual(self.client.post(self.editar, self.dados | {'local': self.novo_local.pk}).status_code, 400)
        self.assertEqual(self.client.post(self.editar, self.dados | {'local': self.novo_local.pk,
            'equipe': self.destino.pk, 'motivo': 'Mudança de sala.'}).status_code, 302)
        evento = self.ativo.historico.first()
        self.assertEqual(evento.alteracoes['local']['antes']['nome'], self.local.nome)
        self.assertEqual(evento.alteracoes['local']['depois']['nome'], self.novo_local.nome)
        self.local.nome = 'Nome posterior'; self.local.save()
        evento.refresh_from_db()
        self.assertEqual(evento.alteracoes['local']['antes']['nome'], 'Escritório A')

    def test_edicao_antiga_nao_sobrescreve_movimentacao(self):
        dados = self.dados | {'motivo': 'Primeira alteração.', 'nome': 'Novo nome'}
        self.assertEqual(self.client.post(self.editar, dados).status_code, 302)
        self.assertEqual(self.client.post(self.editar, dados | {'nome': 'Tela antiga'}).status_code, 409)
        self.ativo.refresh_from_db()
        self.assertEqual((self.ativo.nome, self.ativo.versao, self.ativo.historico.count()), ('Novo nome', 1, 2))

    def test_noop_nao_cria_movimentacao(self):
        self.assertEqual(self.client.post(self.editar, self.dados | {'motivo': 'Sem mudanças.'}).status_code, 302)
        self.assertEqual(self.ativo.historico.count(), 1)

    def test_identificador_unico_ignora_caixa_espacos_e_unicode_equivalente(self):
        self.assertEqual(self.client.post(reverse('criar_ativo'), self.dados | {'patrimonio': ' ti-0001 '}).status_code, 400)
        self.assertEqual(self.client.post(reverse('criar_ativo'), self.dados | {'patrimonio': 'Á-02'}).status_code, 302)
        self.assertEqual(self.client.post(reverse('criar_ativo'), self.dados | {'patrimonio': 'a\u0301-02'}).status_code, 400)

    def test_escopo_da_ti_e_responsavel_nao_concede_acesso(self):
        for usuario, esperado in ((self.admin, 200), (self.tecnico, 200), (self.outro, 404), (self.cliente, 404)):
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(self.detalhe).status_code, esperado)
        self.client.force_login(self.cliente)
        self.assertEqual(self.client.get(reverse('listar_ativos')).status_code, 403)
        self.assertEqual(self.client.get(reverse('exportar_ativos')).status_code, 403)

    def test_editar_criar_exportar_e_locais_exigem_administrador(self):
        self.client.force_login(self.tecnico)
        for url in (self.editar, reverse('criar_ativo'), reverse('gerenciar_locais_ativos'),
                reverse('criar_local_ativo'), reverse('editar_local_ativo', args=[self.local.pk]), reverse('exportar_ativos')):
            self.assertEqual(self.client.get(url).status_code, 403)
            self.assertIn(self.client.post(url, self.dados).status_code, (403, 405))

    def test_revogacao_por_equipe_inativa_ou_saida_de_integrante(self):
        self.client.force_login(self.tecnico)
        self.equipe.ativa = False; self.equipe.save()
        self.assertEqual(self.client.get(self.detalhe).status_code, 404)
        self.equipe.ativa = True; self.equipe.save()
        IntegranteEquipe.objects.filter(usuario=self.tecnico).delete()
        self.assertEqual(self.client.get(self.detalhe).status_code, 404)

    def test_filtros_nao_revelam_locais_ou_responsaveis_de_outras_equipes(self):
        Ativo.objects.create(patrimonio='B-1', nome='Segredo B', equipe=self.destino, local=self.novo_local, responsavel=self.outro)
        self.client.force_login(self.tecnico)
        r = self.client.get(reverse('listar_ativos'))
        self.assertNotContains(r, self.novo_local.nome)
        self.assertNotContains(r, self.outro.username)
        self.assertEqual(self.client.get(reverse('listar_ativos'), {'equipe': self.destino.pk}).status_code, 400)
        self.assertEqual(self.client.get(reverse('listar_ativos'), {'local': self.novo_local.pk}).status_code, 400)

    def test_csv_tem_todos_filtrados_e_neutraliza_formulas(self):
        for i in range(27):
            self.client.post(reverse('criar_ativo'), self.dados | {'patrimonio': f'Z-{i:03}', 'nome': '=1+1'})
        r = self.client.get(reverse('exportar_ativos'), {'q': 'z-'})
        self.assertEqual(r.status_code, 200)
        linhas = list(csv.reader(StringIO(r.content.decode('utf-8-sig')), delimiter=';'))
        self.assertEqual(len(linhas), 28)
        self.assertEqual(linhas[1][1], '\t=1+1')
        self.assertNotIn('TI-0001', r.content.decode())
        self.assertEqual(self.client.get(reverse('exportar_ativos'), {'status': 'inexistente'}).status_code, 400)

    def test_local_inativo_rejeitado_em_novo_ativo_mas_preservado_na_edicao(self):
        self.local.ativo = False; self.local.save()
        self.assertEqual(self.client.post(reverse('criar_ativo'), self.dados | {'patrimonio': 'NOVO'}).status_code, 400)
        self.assertEqual(self.client.post(self.editar, self.dados | {'motivo': 'Mantendo local.', 'modelo': 'Novo'}).status_code, 302)

    def test_revalida_local_apos_formulario(self):
        original = AtivoForm.is_valid
        def desativar(form):
            valido = original(form)
            LocalAtivo.objects.filter(pk=self.novo_local.pk).update(ativo=False)
            return valido
        with patch.object(AtivoForm, 'is_valid', desativar):
            self.assertEqual(self.client.post(self.editar, self.dados | {'motivo': 'Troca.', 'local': self.novo_local.pk}).status_code, 400)
        self.ativo.refresh_from_db()
        self.assertEqual(self.ativo.local_id, self.local.pk)

    def test_equipe_e_responsavel_inativos_nao_aceitam_nova_atribuicao(self):
        self.destino.ativa = False; self.destino.save()
        self.outro.is_active = False; self.outro.save()
        for alteracao in ({'equipe': self.destino.pk}, {'responsavel': self.outro.pk}):
            self.assertEqual(self.client.post(self.editar, self.dados | {'motivo': 'Troca.'} | alteracao).status_code, 400)
        self.cliente.is_active = False; self.cliente.save()
        self.assertEqual(self.client.post(self.editar, self.dados | {'motivo': 'Mantendo responsável.', 'nome': 'Novo'}).status_code, 302)

    def test_inativar_local_sem_excluir_vinculos_e_recusar_edicao_antiga(self):
        url = reverse('editar_local_ativo', args=[self.local.pk])
        dados = {'nome': self.local.nome, 'descricao': 'Sala antiga', 'versao_atual': 0}
        self.assertEqual(self.client.post(url, dados).status_code, 302)
        self.assertEqual(self.client.post(url, dados | {'nome': 'Sobrescrever'}).status_code, 409)
        self.local.refresh_from_db()
        self.assertFalse(self.local.ativo)
        self.assertEqual(self.ativo.local_id, self.local.pk)
        self.assertEqual(self.client.post(reverse('criar_local_ativo'), dados | {'nome': ' escritório a '}).status_code, 400)

    def test_falha_no_historico_desfaz_edicao_e_auditoria(self):
        with patch('helpdesk.ativos.HistoricoAtivo.objects.create', side_effect=RuntimeError('Indisponível')):
            with self.assertRaises(RuntimeError):
                self.client.post(self.editar, self.dados | {'motivo': 'Troca.', 'nome': 'Não salvar'})
        self.ativo.refresh_from_db()
        self.assertEqual(self.ativo.nome, self.dados['nome'])
        self.assertEqual(self.ativo.historico.count(), 1)

    def test_vincular_preserva_sla_status_e_interacoes(self):
        antes = (self.ticket.data_vencimento, self.ticket.data_atualizacao, self.ticket.ultima_interacao_em, self.ticket.status)
        self.assertEqual(self.vincular().status_code, 302)
        self.ticket.refresh_from_db()
        self.assertEqual((self.ticket.data_vencimento, self.ticket.data_atualizacao, self.ticket.ultima_interacao_em, self.ticket.status), antes)
        self.assertEqual((self.ticket.ativo_patrimonio, self.ticket.ativo_nome), ('TI-0001', self.dados['nome']))
        self.assertEqual(self.ticket.historico_ativos.get().autor, self.tecnico)
        self.assertEqual(self.ticket.comentarios.count(), 0)

    def test_remover_vinculo_preserva_eventos_e_nao_repete_noop(self):
        self.vincular(); self.assertEqual(self.vincular().status_code, 302)
        self.assertEqual(self.ticket.historico_ativos.count(), 1)
        self.assertEqual(self.vincular(ativo='').status_code, 302)
        self.ticket.refresh_from_db()
        self.assertIsNone(self.ticket.ativo_id)
        self.assertEqual(self.ticket.ativo_patrimonio, '')
        self.assertEqual(self.ticket.historico_ativos.first().anterior, 'TI-0001 — Notebook de testes')

    def test_solicitante_nao_ve_ativo_ou_historico_mesmo_sendo_responsavel(self):
        self.vincular()
        self.client.force_login(self.cliente)
        r = self.client.get(self.detalhe_chamado)
        for texto in ('TI-0001', 'Ativo do chamado', self.dados['numero_serie'], self.dados['observacoes']):
            self.assertNotContains(r, texto)
        self.assertNotIn('ativo_form', r.context)
        self.assertEqual(self.client.post(self.vinculo, {}).status_code, 403)

    def test_tecnico_sem_atribuicao_nao_vincula_e_coordenador_pode(self):
        self.ticket.tecnico = None; self.ticket.save()
        self.assertEqual(self.vincular().status_code, 403)
        IntegranteEquipe.objects.filter(usuario=self.tecnico).update(coordenador=True)
        self.assertEqual(self.vincular().status_code, 302)

    def test_administrador_vincula_sem_assumir_chamado(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(self.vinculo, dict(ativo=self.ativo.pk, motivo='Correção administrativa.',
            versao_ativo=0, **dados_situacao(self.ticket))).status_code, 302)

    def test_recusa_ativo_de_outra_equipe_baixado_ou_inexistente(self):
        outro = Ativo.objects.create(patrimonio='OUTRO', nome='Outro', local=self.local, equipe=self.destino)
        for pk in (outro.pk, 999999):
            self.assertEqual(self.vincular(ativo=pk).status_code, 400)
        Ativo.objects.filter(pk=self.ativo.pk).update(status='baixado')
        self.assertEqual(self.vincular().status_code, 400)

    def test_revalida_ativo_movimentado_apos_formulario(self):
        original = VinculoAtivoForm.is_valid
        def mover(form):
            valido = original(form)
            Ativo.objects.filter(pk=self.ativo.pk).update(equipe=self.destino)
            return valido
        with patch.object(VinculoAtivoForm, 'is_valid', mover):
            self.assertEqual(self.vincular().status_code, 400)
        self.assertFalse(self.ticket.historico_ativos.exists())

    def test_tres_versoes_e_motivo_obrigatorios(self):
        for campo in ('versao_status', 'versao_atribuicao', 'versao_ativo'):
            self.assertEqual(self.vincular(**{campo: 999}).status_code, 409)
        self.assertEqual(self.vincular(motivo='   ').status_code, 400)
        self.assertEqual(self.vincular(motivo='x'*501).status_code, 400)
        self.assertFalse(self.ticket.historico_ativos.exists())

    def test_movimentar_ativo_revoga_acesso_mas_preserva_referencia_do_chamado(self):
        self.vincular(); self.client.force_login(self.admin)
        self.client.post(self.editar, self.dados | {'motivo': 'Movimentação.', 'equipe': self.destino.pk, 'nome': 'NOME-ATUAL-RESTRITO'})
        self.client.force_login(self.tecnico)
        self.assertEqual(self.client.get(self.detalhe).status_code, 404)
        r = self.client.get(self.detalhe_chamado)
        self.assertContains(r, 'TI-0001 — Notebook de testes')
        self.assertNotContains(r, 'NOME-ATUAL-RESTRITO')
        self.assertNotContains(r, f'href="{self.detalhe}"')
        self.client.force_login(self.outro)
        self.assertEqual(self.client.get(self.detalhe).status_code, 200)
        self.assertNotContains(self.client.get(self.detalhe), self.ticket.titulo)

    def test_ciclos_preservam_ativos_anteriores_apos_reabertura(self):
        self.vincular()
        self.client.post(reverse('fechar_chamado', args=[self.ticket.pk]), dados_fechamento(self.ticket) | {'resolucao': 'Resolvido.'})
        ciclo = self.ticket.ciclos_concluidos.get()
        self.assertEqual(ciclo.ativo_id, self.ativo.pk)
        self.assertEqual(self.vincular(ativo='').status_code, 403)
        self.client.force_login(self.cliente)
        self.client.post(reverse('reabrir_chamado', args=[self.ticket.pk]), dados_situacao(self.ticket) | {'motivo_reabertura': 'Retorno.'})
        self.assertEqual(self.vincular(ativo='').status_code, 302)
        ciclo.refresh_from_db()
        self.assertEqual((ciclo.ativo_id, ciclo.ativo_patrimonio), (self.ativo.pk, 'TI-0001'))

    def test_novo_chamado_ignora_injecao_de_ativo_pelo_solicitante(self):
        self.client.force_login(self.cliente)
        r = self.client.post(reverse('novo_chamado'), {'titulo': 'Injeção', 'descricao': 'Teste', 'categoria': 'Software',
            'prioridade': 'Normal', 'ativo': self.ativo.pk, 'ativo_patrimonio': 'Falso'})
        self.assertEqual(r.status_code, 302)
        self.assertIsNone(Chamado.objects.get(titulo='Injeção').ativo_id)

    def test_admin_django_nao_permite_editar_ou_excluir_inventario_e_historico(self):
        from django.test import RequestFactory
        req = RequestFactory().get('/admin/'); req.user = self.admin
        for modelo in (Ativo, LocalAtivo, HistoricoAtivo, HistoricoAtivoChamado):
            consulta = admin.site._registry[modelo]
            self.assertFalse(consulta.has_add_permission(req))
            self.assertFalse(consulta.has_change_permission(req))
            self.assertFalse(consulta.has_delete_permission(req))
        form = admin.site._registry[Chamado].get_form(req, self.ticket)
        self.assertNotIn('ativo', form.base_fields)
        self.assertNotIn('versao_ativo', form.base_fields)

    def test_admin_django_nao_revela_ativo_ao_solicitante_staff_ou_cadastro_movido(self):
        from django.contrib.auth.models import Permission
        self.vincular()
        Ativo.objects.filter(pk=self.ativo.pk).update(nome='NOME-ATUAL-DE-OUTRA-EQUIPE', equipe=self.destino)
        self.cliente.is_staff = True; self.cliente.save()
        permissao = Permission.objects.get(content_type__app_label='helpdesk', codename='view_chamado')
        url = reverse('admin:helpdesk_chamado_change', args=[self.ticket.pk])
        for usuario, interno in ((self.cliente, False), (self.tecnico, True)):
            usuario.user_permissions.add(permissao)
            self.client.force_login(usuario)
            resposta = self.client.get(url)
            self.assertEqual(resposta.status_code, 200)
            self.assertNotContains(resposta, 'NOME-ATUAL-DE-OUTRA-EQUIPE')
            if interno:
                self.assertContains(resposta, 'TI-0001')
            else:
                self.assertNotContains(resposta, 'TI-0001')

    def test_csrf_post_e_cache_dos_dados_privados(self):
        client = Client(enforce_csrf_checks=True); client.force_login(self.admin)
        self.assertEqual(client.post(self.editar, self.dados).status_code, 403)
        self.assertEqual(self.client.get(self.vinculo).status_code, 405)
        for url in (reverse('listar_ativos'), self.detalhe, reverse('exportar_ativos')):
            self.assertIn('no-store', self.client.get(url)['Cache-Control'])

    def test_valores_e_motivo_escapados_em_todas_as_telas(self):
        texto = '<script>alert(1)</script>'
        self.client.post(self.editar, self.dados | {'motivo': texto, 'nome': texto})
        self.assertNotContains(self.client.get(self.detalhe), texto)
        self.assertContains(self.client.get(self.detalhe), '&lt;script&gt;')


class MigracaoInventarioTests(TransactionTestCase):
    def tearDown(self):
        restaurar_migracoes_atuais()
        super().tearDown()

    def test_legados_preservados_sem_ativo_inventado(self):
        anterior, atual = ('helpdesk', '0030_fechamento_estruturado'), ('helpdesk', '0031_inventario_ativos')
        executor = MigrationExecutor(connection); executor.migrate([anterior])
        apps = executor.loader.project_state([anterior]).apps
        user = apps.get_model('auth', 'User').objects.create(username='legado-inventario')
        equipe = apps.get_model('helpdesk', 'Equipe').objects.create(nome='Legada')
        ticket = apps.get_model('helpdesk', 'Chamado').objects.create(titulo='Legado', descricao='Legado', solicitante_id=user.pk, equipe_id=equipe.pk)
        ciclo = apps.get_model('helpdesk', 'CicloAtendimento').objects.create(chamado_id=ticket.pk, numero=1,
            equipe_id=equipe.pk, prioridade='Normal', status='Resolvido', data_criacao=timezone.now(), data_atualizacao=timezone.now(),
            sintoma='Sintoma anterior', solucao='Solução anterior')
        executor = MigrationExecutor(connection); executor.migrate([atual])
        apps = executor.loader.project_state([atual]).apps
        for modelo, pk in (('Chamado', ticket.pk), ('CicloAtendimento', ciclo.pk)):
            objeto = apps.get_model('helpdesk', modelo).objects.get(pk=pk)
            self.assertIsNone(objeto.ativo_id)
            self.assertEqual((objeto.ativo_patrimonio, objeto.ativo_nome), ('', ''))
        self.assertEqual(apps.get_model('helpdesk', 'CicloAtendimento').objects.get(pk=ciclo.pk).solucao, 'Solução anterior')
        self.assertEqual(apps.get_model('helpdesk', 'Ativo').objects.count(), 0)


@skipUnless(connection.vendor == 'postgresql', 'Requer PostgreSQL para validar locks entre conexões.')
class ConcorrenciaInventarioTests(TransactionTestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('pg-inventario', password=None)
        self.equipe, _ = Equipe.objects.get_or_create(triagem_padrao=True, defaults={'nome': 'Triagem inventário'})
        self.local = LocalAtivo.objects.create(nome='Sala de teste')
        self.ativo = Ativo.objects.create(patrimonio='PG-01', nome='Notebook', local=self.local, equipe=self.equipe)

    def disputar(self, url, dados):
        barreira = Barrier(2); pk = self.admin.pk
        def postar():
            try:
                client = Client(); client.force_login(User.objects.get(pk=pk))
                barreira.wait(timeout=15)
                return client.post(url, dados).status_code
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(postar) for _ in range(2)]
            return [f.result(timeout=30) for f in futures]

    def test_dois_administradores_nao_sobrescrevem_mesma_versao(self):
        dados = dict(patrimonio='PG-01', nome='Novo', tipo='outro', fabricante='', modelo='', numero_serie='',
            status='em_uso', local=self.local.pk, equipe=self.equipe.pk, responsavel='', observacoes='',
            versao_atual=0, motivo='Uma alteração.')
        self.assertCountEqual(self.disputar(reverse('editar_ativo', args=[self.ativo.pk]), dados), [302, 409])
        self.assertEqual(self.ativo.historico.count(), 1)
        self.ativo.refresh_from_db(); self.assertEqual(self.ativo.versao, 1)

    def test_dois_vinculos_criam_um_evento(self):
        ticket = Chamado.objects.create(titulo='Concorrência', descricao='Teste', solicitante=self.admin, equipe=self.equipe)
        dados = dict(ativo=self.ativo.pk, motivo='Um vínculo.', versao_ativo=0, versao_status=0, versao_atribuicao=0)
        self.assertCountEqual(self.disputar(reverse('vincular_ativo_chamado', args=[ticket.pk]), dados), [302, 409])
        self.assertEqual(ticket.historico_ativos.count(), 1)
