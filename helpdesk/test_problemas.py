import csv
from io import StringIO
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse

from .forms_equipes import EquipeForm
from .models import (Problema, NotaProblema, EventoProblema, CicloProblema,
    VinculoProblemaChamado, VinculoProblemaAtivo, Chamado, Ativo, LocalAtivo,
    Equipe, IntegranteEquipe, RegistroAuditoria, Notificacao, Comentario, ResolucaoConquista)
from .problemas import criar_problema, editar_problema, ConflitoProblema, INVESTIGACAO_CAMPOS
from .user_security import validar_pendencias


class ProblemasTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('admin-prb', password=None)
        self.tecnico = User.objects.create_user('tecnico-prb', is_staff=True)
        self.coord = User.objects.create_user('coord-prb', is_staff=True)
        self.membro = User.objects.create_user('membro-prb', is_staff=True)
        self.outro = User.objects.create_user('outra-equipe-prb', is_staff=True)
        self.cliente = User.objects.create_user('cliente-prb')
        self.equipe = Equipe.objects.get(triagem_padrao=True)
        self.destino = Equipe.objects.create(nome='Equipe PRB reservada B')
        for u in (self.tecnico, self.coord, self.membro):
            IntegranteEquipe.objects.create(equipe=self.equipe, usuario=u, coordenador=u == self.coord)
        IntegranteEquipe.objects.create(equipe=self.destino, usuario=self.outro, coordenador=True)
        self.local = LocalAtivo.objects.create(nome='Local fictício PRB')
        self.ativos = [Ativo.objects.create(patrimonio=f'PRB-TI-{i}', nome=f'Equipamento fictício {i}',
            equipe=self.equipe, local=self.local, responsavel=self.cliente, numero_serie='SERIE-PRIVADA') for i in (1, 2)]
        self.ativo_b = Ativo.objects.create(patrimonio='B-SEGREDO', nome='Ativo reservado B', equipe=self.destino, local=self.local)
        self.chamados = [Chamado.objects.create(titulo=f'Chamado individual PRB {i}', descricao='Atendimento preservado',
            solicitante=self.cliente, tecnico=self.tecnico, equipe=self.equipe) for i in (1, 2)]
        self.chamado_b = Chamado.objects.create(titulo='CHAMADO-RESERVADO-B', descricao='Privado B', solicitante=self.tecnico, equipe=self.destino)
        self.dados = {'titulo': 'Instabilidade recorrente fictícia', 'descricao': 'Falha em vários equipamentos',
            'sintoma': 'Conexão interrompida', 'impacto': 'Duas estações', 'prioridade': 'Alta',
            'equipe': self.equipe, 'responsavel': self.tecnico, 'versao_atual': 0}
        self.problema = criar_problema(self.admin, self.dados)
        self.url = reverse('detalhe_problema', args=[self.problema.pk])
        self.investigacao = {'diagnostico': 'Diagnóstico privado PRB', 'contorno': 'Contorno temporário PRB',
            'causa_raiz': 'Causa confirmada no equipamento de rede', 'causa_confirmada': True,
            'solucao': 'Solução definitiva PRB', 'validacao': 'Verificado em duas estações por 30 minutos'}
        self.client.force_login(self.tecnico)

    def post(self, nome, usuario=None, **dados):
        self.problema.refresh_from_db()
        if usuario:
            self.client.force_login(usuario)
        return self.client.post(reverse(nome, args=[self.problema.pk]),
            {'versao_atual': self.problema.versao, **dados})

    def resolver(self):
        self.assertEqual(self.post('situacao_problema', destino='investigacao', motivo='Iniciar investigação.').status_code, 302)
        self.assertEqual(self.post('investigar_problema', **self.investigacao).status_code, 302)
        self.assertEqual(self.post('situacao_problema', destino='resolvido', motivo='Validado com evidências.').status_code, 302)

    def vincular(self, tipo, alvo, **extras):
        return self.post('vincular_'+tipo+'_problema', alvo=alvo.pk, motivo='Referência da investigação.', **extras)

    def test_cadastro_proprio_tem_autoria_ciclo_e_auditoria_sem_conteudo(self):
        p = self.problema
        self.assertEqual((p.estado, p.ciclo_atual, p.versao, p.criado_por), ('aberto', 1, 1, self.admin))
        self.assertEqual((p.eventos.get().autor, p.ciclos.count()), (self.admin, 0))
        self.assertNotIn(p.descricao, str(RegistroAuditoria.objects.filter(objeto='helpdesk.problema').values('alteracoes')))

    def test_formulario_recusa_vazios_limites_e_responsavel_alheio(self):
        self.client.force_login(self.admin)
        dados = {**self.dados, 'equipe': self.equipe.pk, 'responsavel': self.tecnico.pk}
        for campo, valor in (('titulo', ' '), ('descricao', '\n '), ('sintoma', ''),
                ('titulo', 'x'*201), ('descricao', 'x'*10001), ('sintoma', 'x'*1001),
                ('impacto', 'x'*2001), ('responsavel', self.outro.pk), ('versao_atual', '')):
            with self.subTest(campo=campo, valor=str(valor)[:20]):
                self.assertEqual(self.client.post(reverse('criar_problema'), dados | {campo: valor}).status_code, 400)
                self.assertEqual(Problema.objects.count(), 1)

    def test_administrador_sem_papel_tecnico_consegue_operar_na_fila(self):
        p = criar_problema(self.admin, self.dados | {'responsavel': None})
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(reverse('investigar_problema', args=[p.pk]),
            self.investigacao | {'versao_atual': p.versao}).status_code, 302)
        p.refresh_from_db()
        self.assertIsNone(p.responsavel_id)
        self.assertFalse(IntegranteEquipe.objects.filter(usuario=self.admin).exists())

    def test_solicitante_responsavel_por_ativo_e_outra_equipe_nao_acessam(self):
        for usuario in (self.cliente, self.outro):
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(self.url).status_code, 404)
            self.assertEqual(self.post('nota_problema', texto='Forjado').status_code, 404)
        self.client.force_login(self.cliente)
        self.assertEqual(self.client.get(reverse('listar_problemas')).status_code, 403)
        self.assertEqual(self.client.get(reverse('criar_problema')).status_code, 403)
        self.assertNotContains(self.client.get(reverse('lista_chamados')), 'href="/problemas/"')

    def test_ti_nao_recebe_opcoes_de_equipe_ou_responsavel_alheios(self):
        criar_problema(self.admin, self.dados | {'titulo': 'PRB RESERVADO B', 'equipe': self.destino, 'responsavel': self.outro})
        r = self.client.get(reverse('listar_problemas'))
        for texto in ('PRB RESERVADO B', self.destino.nome, self.outro.username):
            self.assertNotContains(r, texto)
        self.assertEqual(self.client.get(reverse('listar_problemas'), {'equipe': self.destino.pk}).status_code, 400)
        self.assertEqual(self.client.get(reverse('listar_problemas'), {'responsavel': self.outro.pk}).status_code, 400)
        self.assertEqual(self.client.get(reverse('listar_problemas'), {'q': '9'*100}).status_code, 200)

    def test_autenticacao_csrf_e_metodos_protegem_todas_mutacoes(self):
        for nome in ('nota_problema', 'situacao_problema', 'assumir_problema', 'vincular_chamado_problema', 'vincular_ativo_problema'):
            url = reverse(nome, args=[self.problema.pk])
            self.assertEqual(self.client.get(url).status_code, 405)
            protegido = Client(enforce_csrf_checks=True)
            protegido.force_login(self.tecnico)
            self.assertEqual(protegido.post(url, {'versao_atual': 1}).status_code, 403)
            self.assertEqual(Client().post(url).status_code, 302)

    def test_membro_pode_registrar_nota_mas_nao_investigar_ou_distribuir(self):
        self.assertEqual(self.post('nota_problema', self.membro, texto='Contribuição interna').status_code, 302)
        self.assertEqual(self.post('investigar_problema', **self.investigacao).status_code, 403)
        self.assertEqual(self.post('distribuir_problema', equipe=self.equipe.pk, responsavel=self.membro.pk, motivo='Troca').status_code, 403)
        self.assertEqual(self.problema.notas.get().autor, self.membro)
        self.assertEqual(self.post('investigar_problema', self.coord, **self.investigacao).status_code, 403)

    def test_assumir_exige_integrante_ativo_versao_motivo_e_fila(self):
        Problema.objects.filter(pk=self.problema.pk).update(responsavel=None)
        self.assertEqual(self.post('assumir_problema', motivo=' ').status_code, 400)
        self.assertEqual(self.post('assumir_problema', motivo='Assumo a investigação.').status_code, 302)
        self.problema.refresh_from_db()
        self.assertEqual((self.problema.responsavel, self.problema.estado), (self.tecnico, 'investigacao'))
        self.assertEqual(self.post('assumir_problema', self.membro, motivo='Duplicado').status_code, 403)

    def test_hipotese_e_contorno_nao_substituem_causa_e_solucao(self):
        self.assertEqual(self.post('situacao_problema', destino='resolvido', motivo='Pular investigação').status_code, 400)
        self.post('situacao_problema', destino='investigacao', motivo='Iniciar')
        self.assertEqual(self.post('investigar_problema', **(self.investigacao | {'causa_confirmada': False, 'solucao': '', 'validacao': ''})).status_code, 302)
        self.problema.refresh_from_db()
        self.assertFalse(self.problema.erro_conhecido)
        self.assertEqual(self.post('situacao_problema', destino='resolvido', motivo='Somente contorno').status_code, 400)
        self.assertFalse(self.problema.ciclos.exists())

    def test_confirmar_causa_exige_diagnostico_e_raiz_sem_gravacao_parcial(self):
        versao = self.problema.versao
        for campo in ('diagnostico', 'causa_raiz'):
            r = self.post('investigar_problema', **(self.investigacao | {campo: ' '}))
            self.assertEqual(r.status_code, 400)
        self.problema.refresh_from_db()
        self.assertEqual(self.problema.versao, versao)
        self.assertFalse(self.problema.causa_confirmada)

    def test_tratamento_exige_diagnostico_e_transicoes_terminal_sao_protegidas(self):
        self.post('situacao_problema', destino='investigacao', motivo='Iniciar')
        self.assertEqual(self.post('situacao_problema', destino='tratamento', motivo='Ainda sem diagnóstico').status_code, 400)
        self.post('investigar_problema', **self.investigacao)
        self.assertEqual(self.post('situacao_problema', destino='tratamento', motivo='Aplicar correção').status_code, 302)
        self.assertEqual(self.post('situacao_problema', destino='investigacao', motivo='Retomar análise').status_code, 302)
        self.post('situacao_problema', destino='resolvido', motivo='Validado')
        self.assertEqual(self.post('situacao_problema', destino='cancelado', motivo='Cancelar resolvido').status_code, 400)
        self.assertEqual(self.post('investigar_problema', **self.investigacao).status_code, 403)

    def test_resolver_preserva_resultado_e_encerramento_exige_coordenacao(self):
        self.resolver()
        ciclo = CicloProblema.objects.values().get(problema=self.problema)
        self.assertEqual(ciclo['solucao'], self.investigacao['solucao'])
        self.assertEqual(self.post('situacao_problema', destino='encerrado', motivo='Parecer técnico').status_code, 400)
        self.assertEqual(self.post('situacao_problema', self.coord, destino='encerrado', motivo='').status_code, 400)
        self.assertEqual(self.post('situacao_problema', destino='encerrado', motivo='Validação aceita pela coordenação.').status_code, 302)
        self.assertEqual(CicloProblema.objects.values().get(problema=self.problema), ciclo)
        self.assertEqual(self.post('nota_problema', texto='Terminal').status_code, 403)

    def test_cancelamento_separado_exige_motivo_e_nao_inventa_causa(self):
        self.assertEqual(self.post('situacao_problema', destino='cancelado', motivo=' ').status_code, 400)
        self.assertEqual(self.post('situacao_problema', destino='cancelado', motivo='Duplicidade confirmada.').status_code, 302)
        ciclo = self.problema.ciclos.get()
        self.assertEqual((ciclo.resultado, ciclo.causa_confirmada, ciclo.solucao), ('cancelado', False, ''))
        self.assertEqual(ciclo.motivo, 'Duplicidade confirmada.')

    def test_reabrir_limpa_investigacao_e_preserva_resultado_vinculos_e_notas(self):
        self.vincular('ativo', self.ativos[0])
        self.vincular('chamado', self.chamados[0])
        self.post('nota_problema', texto='Evidência do primeiro ciclo')
        self.resolver()
        anterior = CicloProblema.objects.values().get(problema=self.problema)
        self.assertEqual(self.post('situacao_problema', destino='reabrir', motivo='Falha voltou após a validação.').status_code, 302)
        self.problema.refresh_from_db()
        self.assertEqual((self.problema.estado, self.problema.ciclo_atual), ('investigacao', 2))
        self.assertTrue(all(getattr(self.problema, c) == (False if c == 'causa_confirmada' else '') for c in INVESTIGACAO_CAMPOS))
        self.assertIsNone(self.problema.concluido_em)
        self.assertEqual((self.problema.notas.count(), self.problema.vinculos_chamados.count(), self.problema.vinculos_ativos.count()), (1, 1, 1))
        self.post('investigar_problema', **(self.investigacao | {'solucao': 'Segunda solução diferente'}))
        self.post('situacao_problema', destino='resolvido', motivo='Segunda validação')
        self.assertEqual(CicloProblema.objects.values().get(problema=self.problema, numero=1), anterior)
        self.assertEqual(self.problema.ciclos.get(numero=2).solucao, 'Segunda solução diferente')

    def test_snapshot_de_ativos_e_autoria_independem_de_nomes_atuais(self):
        self.vincular('ativo', self.ativos[0])
        self.resolver()
        anterior = CicloProblema.objects.values().get(problema=self.problema)
        self.ativos[0].nome = 'Nome atual diferente'; self.ativos[0].save()
        self.equipe.nome = 'Nome de equipe posterior'; self.equipe.save()
        self.tecnico.first_name = 'Nome posterior'; self.tecnico.save()
        self.assertEqual(CicloProblema.objects.values().get(problema=self.problema), anterior)

    def test_resolucao_duplicada_e_reabertura_antiga_retornam_conflito(self):
        self.resolver()
        self.problema.refresh_from_db()
        versao = self.problema.versao-1
        self.assertEqual(self.post('situacao_problema', destino='resolvido', motivo='Envio repetido', versao_atual=versao).status_code, 409)
        self.assertEqual(self.problema.ciclos.count(), 1)

    def test_referencias_reversas_aparecem_somente_para_ti_autorizada(self):
        self.vincular('chamado', self.chamados[0])
        self.vincular('ativo', self.ativos[0])
        chamado_url = reverse('detalhes_chamado', args=[self.chamados[0].pk])
        ativo_url = reverse('detalhe_ativo', args=[self.ativos[0].pk])
        self.assertContains(self.client.get(chamado_url), self.problema.titulo)
        self.assertContains(self.client.get(ativo_url), self.problema.titulo)
        self.client.force_login(self.cliente)
        self.assertNotContains(self.client.get(chamado_url), self.problema.titulo)
        self.assertNotContains(self.client.get(chamado_url), 'Problemas relacionados')

    def test_edicao_de_usuario_exibe_responsabilidades_de_prb_e_bloqueia_inativacao(self):
        self.client.force_login(self.admin)
        url = reverse('editar_usuario', args=[self.tecnico.pk])
        self.assertContains(self.client.get(url), self.problema.titulo)
        self.assertEqual(self.client.post(reverse('alternar_status_usuario', args=[self.tecnico.pk])).status_code, 302)
        self.tecnico.refresh_from_db()
        self.assertTrue(self.tecnico.is_active)

    def test_vinculos_sem_duplicata_e_remocao_preserva_referencia(self):
        self.assertEqual(self.vincular('chamado', self.chamados[0]).status_code, 302)
        eventos = self.problema.eventos.count()
        self.assertEqual(self.vincular('chamado', self.chamados[0]).status_code, 302)
        self.assertEqual(self.problema.eventos.count(), eventos)
        v = self.problema.vinculos_chamados.get()
        self.problema.refresh_from_db()
        self.assertEqual(self.client.post(reverse('remover_chamado_problema', args=[self.problema.pk, v.pk]),
            {'versao_atual': self.problema.versao, 'motivo': 'Referência descartada.'}).status_code, 302)
        self.assertFalse(VinculoProblemaChamado.objects.get(pk=v.pk).ativo)
        self.assertEqual(self.vincular('chamado', self.chamados[0]).status_code, 302)
        self.assertEqual(VinculoProblemaChamado.objects.get(pk=v.pk).ativo, True)
        self.assertEqual(VinculoProblemaChamado.objects.count(), 1)

    def test_vinculos_alheios_e_ativo_baixado_sao_recusados_inclusive_para_admin(self):
        for usuario in (self.tecnico, self.admin):
            self.client.force_login(usuario)
            self.assertEqual(self.vincular('chamado', self.chamado_b).status_code, 400)
            self.assertEqual(self.vincular('ativo', self.ativo_b).status_code, 400)
            self.ativos[0].status = 'baixado'; self.ativos[0].save()
            self.assertEqual(self.vincular('ativo', self.ativos[0]).status_code, 400)
        self.assertFalse(self.problema.vinculos_ativos.exists())

    def test_chamado_movido_e_redigido_em_vinculos_eventos_e_ciclos(self):
        ticket = self.chamados[0]
        self.vincular('chamado', ticket)
        self.resolver()
        Chamado.objects.filter(pk=ticket.pk).update(equipe=self.destino)
        r = self.client.get(self.url)
        self.assertContains(r, 'Referência indisponível')
        self.assertNotContains(r, ticket.titulo)
        self.assertNotContains(r, f'href="{reverse("detalhes_chamado", args=[ticket.pk])}"')
        self.assertNotContains(r, 'CHAMADO-RESERVADO-B')

    def test_ativo_movido_mantem_rotulo_historico_sem_link_ou_dados_atuais(self):
        ativo = self.ativos[0]
        self.vincular('ativo', ativo)
        self.resolver()
        Ativo.objects.filter(pk=ativo.pk).update(equipe=self.destino, nome='NOME-ATUAL-PRIVADO')
        r = self.client.get(self.url)
        self.assertContains(r, ativo.nome)
        self.assertNotContains(r, 'NOME-ATUAL-PRIVADO')
        self.assertNotContains(r, 'SERIE-PRIVADA')
        self.assertNotContains(r, f'href="{reverse("detalhe_ativo", args=[ativo.pk])}"')

    def test_transferencia_revoga_equipe_antiga_e_revalida_responsavel(self):
        self.assertEqual(self.post('distribuir_problema', self.coord, equipe=self.destino.pk,
            responsavel=self.tecnico.pk, motivo='Responsável incompatível').status_code, 400)
        self.assertEqual(self.post('distribuir_problema', equipe=self.destino.pk,
            responsavel=self.outro.pk, motivo='Análise pela equipe de destino.').status_code, 302)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.client.force_login(self.outro)
        self.assertContains(self.client.get(self.url), self.dados['descricao'])
        self.problema.refresh_from_db()
        self.assertEqual(self.problema.responsavel, self.outro)
        evento = self.problema.eventos.get(acao='transferido')
        self.assertEqual(evento.alteracoes['equipe_id'], {'antes': self.equipe.nome, 'depois': self.destino.nome})
        self.assertEqual(evento.alteracoes['responsavel_id'], {'antes': self.tecnico.username, 'depois': self.outro.username})

    def test_tela_antiga_e_duplo_envio_nao_sobrescrevem_nem_duplicam(self):
        versao = self.problema.versao
        self.assertEqual(self.post('nota_problema', texto='Primeiro envio', versao_atual=versao).status_code, 302)
        r = self.post('nota_problema', texto='Texto preservado da tela antiga', versao_atual=versao)
        self.assertContains(r, 'Texto preservado da tela antiga', status_code=409)
        self.assertEqual(self.problema.notas.count(), 1)
        self.assertEqual(self.post('investigar_problema', **self.investigacao, versao_atual=versao).status_code, 409)
        self.problema.refresh_from_db()
        self.assertEqual(self.problema.diagnostico, '')

    def test_falha_na_auditoria_reverte_nota_vinculo_e_resolucao(self):
        for nome, dados in (('nota_problema', {'texto': 'Não deve persistir'}),
                ('vincular_ativo_problema', {'alvo': self.ativos[0].pk, 'motivo': 'Não deve persistir'})):
            with patch('helpdesk.problemas.registrar', side_effect=RuntimeError('Falha simulada')):
                with self.assertRaises(RuntimeError):
                    self.post(nome, **dados)
        self.assertFalse(NotaProblema.objects.exists())
        self.assertFalse(VinculoProblemaAtivo.objects.exists())
        self.problema.refresh_from_db()
        self.assertEqual((self.problema.versao, self.problema.eventos.count()), (1, 1))
        self.post('situacao_problema', destino='investigacao', motivo='Iniciar')
        self.post('investigar_problema', **self.investigacao)
        with patch('helpdesk.problemas.registrar', side_effect=RuntimeError('Falha simulada')):
            with self.assertRaises(RuntimeError):
                self.post('situacao_problema', destino='resolvido', motivo='Não deve persistir')
        self.problema.refresh_from_db()
        self.assertEqual(self.problema.estado, 'investigacao')
        self.assertFalse(self.problema.ciclos.exists())

    def test_get_nao_muda_investigacao_eventos_ou_avisos_e_escapa_html(self):
        self.post('nota_problema', texto='<script>SEGREDO-PRB</script>')
        self.post('investigar_problema', **(self.investigacao | {'solucao': '<b>Solução literal</b>'}))
        antes = list(Problema.objects.values()), EventoProblema.objects.count(), RegistroAuditoria.objects.count(), Notificacao.objects.count()
        for nome in ('detalhe_problema', 'editar_problema', 'investigar_problema'):
            r = self.client.get(reverse(nome, args=[self.problema.pk]))
            self.assertEqual(r.status_code, 200)
            self.assertNotContains(r, '<script>SEGREDO-PRB</script>')
        self.assertEqual((list(Problema.objects.values()), EventoProblema.objects.count(), RegistroAuditoria.objects.count(), Notificacao.objects.count()), antes)

    def test_operar_prb_nao_altera_chamados_sla_conversa_notificacoes_ou_conquistas(self):
        self.vincular('chamado', self.chamados[0])
        self.vincular('chamado', self.chamados[1])
        antes = list(Chamado.objects.order_by('pk').values())
        contagens = (Notificacao.objects.count(), Comentario.objects.count(), ResolucaoConquista.objects.count())
        self.resolver()
        self.post('situacao_problema', self.admin, destino='encerrado', motivo='Aceito')
        self.post('situacao_problema', destino='reabrir', motivo='Nova investigação')
        self.post('situacao_problema', destino='cancelado', motivo='Duplicado')
        self.assertEqual(list(Chamado.objects.order_by('pk').values()), antes)
        self.assertEqual((Notificacao.objects.count(), Comentario.objects.count(), ResolucaoConquista.objects.count()), contagens)

    def test_pendencias_bloqueiam_tecnico_e_equipe_ate_redistribuir(self):
        with self.assertRaises(ValidationError):
            validar_pendencias(self.tecnico.pk, False, True)
        form = EquipeForm({'nome': self.equipe.nome, 'descricao': '', 'ativa': True, 'versao_atual': 0,
            'integrantes': [self.coord.pk, self.membro.pk], 'coordenadores': [self.coord.pk]}, instance=self.equipe)
        self.assertFalse(form.is_valid())
        self.assertIn('problemas/PRBs', str(form.errors))
        self.destino.ativa = True
        p = criar_problema(self.admin, self.dados | {'equipe': self.destino, 'responsavel': self.outro})
        form = EquipeForm({'nome': self.destino.nome, 'descricao': '', 'ativa': False,
            'versao_atual': 0, 'integrantes': [self.outro.pk], 'coordenadores': []}, instance=self.destino)
        self.assertFalse(form.is_valid())
        self.assertIn('problemas/PRBs', str(form.errors))
        self.assertEqual(p.estado, 'aberto')

    def test_reabertura_revalida_responsavel_equipe_inativa_e_ator(self):
        self.resolver()
        IntegranteEquipe.objects.filter(usuario=self.tecnico, equipe=self.equipe).delete()
        self.assertEqual(self.post('situacao_problema', self.admin, destino='reabrir', motivo='Responsável sem vínculo').status_code, 302)
        self.problema.refresh_from_db()
        self.assertIsNone(self.problema.responsavel_id)
        User.objects.filter(pk=self.admin.pk).update(is_active=False)
        with self.assertRaises(PermissionDenied):
            editar_problema(self.problema.pk, self.admin, {**self.investigacao, 'versao_atual': self.problema.versao}, investigacao=True)

    def test_csv_administrativo_tem_todos_filtrados_protege_formulas_e_nao_copia_chamados(self):
        self.assertEqual(self.client.get(reverse('exportar_problemas')).status_code, 403)
        self.client.force_login(self.admin)
        for i in range(23):
            criar_problema(self.admin, self.dados | {'titulo': f'=PRB-FILTRO-{i}'})
        r = self.client.get(reverse('exportar_problemas'), {'q': 'PRB-FILTRO'})
        self.assertEqual(r.status_code, 200)
        linhas = list(csv.DictReader(StringIO(r.content.decode('utf-8-sig')), delimiter=';'))
        self.assertEqual(len(linhas), 23)
        self.assertTrue(all(l['Título'].startswith('\t=PRB-FILTRO') for l in linhas))
        self.assertNotIn(self.chamados[0].titulo, r.content.decode())
        self.assertEqual(self.client.get(reverse('exportar_problemas'), {'estado': 'invalido'}).status_code, 400)

    def test_csv_apos_reabertura_nao_reutiliza_dados_do_resultado_anterior(self):
        self.resolver()
        self.post('situacao_problema', destino='reabrir', motivo='Retorno da recorrência')
        self.client.force_login(self.admin)
        r = self.client.get(reverse('exportar_problemas'))
        linha = list(csv.DictReader(StringIO(r.content.decode('utf-8-sig')), delimiter=';'))[0]
        self.assertEqual((linha['Ciclo atual'], linha['Diagnóstico'], linha['Causa raiz'], linha['Solução definitiva']), ('2', '', '', ''))
        self.assertEqual(linha['Causa confirmada'], 'Não')

    def test_reabrir_equipe_historica_inativa_exige_admin_e_retorna_a_triagem(self):
        p = criar_problema(self.admin, self.dados | {'equipe': self.destino, 'responsavel': self.outro})
        self.problema = p
        self.post('situacao_problema', self.admin, destino='cancelado', motivo='Resultado histórico')
        anterior = CicloProblema.objects.values().get(problema=p)
        self.destino.ativa = False; self.destino.save()
        self.assertEqual(self.post('situacao_problema', self.outro, destino='reabrir', motivo='Sem equipe ativa').status_code, 404)
        self.assertEqual(self.post('situacao_problema', self.admin, destino='reabrir', motivo='Retomar pela triagem ativa').status_code, 302)
        p.refresh_from_db()
        self.assertEqual((p.equipe_id, p.responsavel_id, p.ciclo_atual), (self.equipe.pk, None, 2))
        self.assertEqual(CicloProblema.objects.values().get(problema=p), anterior)

    def test_constraints_impedem_confirmacao_ou_resolucao_forjada_fora_do_formulario(self):
        for valores in ({'causa_confirmada': True}, {'estado': 'resolvido'}, {'ciclo_atual': 0}, {'estado': 'forjado'}):
            with self.subTest(valores=valores), self.assertRaises(IntegrityError), transaction.atomic():
                Problema.objects.filter(pk=self.problema.pk).update(**valores)
        self.problema.refresh_from_db()
        self.assertEqual((self.problema.estado, self.problema.ciclo_atual, self.problema.causa_confirmada), ('aberto', 1, False))

    def test_sem_mudanca_nao_cria_evento_e_permissao_admin_forjada_nao_expoe_prb(self):
        self.assertEqual(self.post('editar_problema', **{c: self.dados[c] for c in ('titulo', 'descricao', 'sintoma', 'impacto', 'prioridade')}).status_code, 302)
        self.problema.refresh_from_db()
        self.assertEqual((self.problema.versao, self.problema.eventos.count()), (1, 1))
        from django.contrib.auth.models import Permission
        self.membro.user_permissions.add(Permission.objects.get(content_type__app_label='helpdesk', codename='view_problema'))
        self.client.force_login(self.membro)
        self.assertEqual(self.client.get(reverse('admin:helpdesk_problema_changelist')).status_code, 403)

    def test_admin_e_consulta_exclusiva_sem_escrita_ou_exclusao(self):
        modelos = (Problema, NotaProblema, EventoProblema, CicloProblema, VinculoProblemaAtivo, VinculoProblemaChamado)
        for usuario in (self.tecnico, self.cliente):
            self.client.force_login(usuario)
            for modelo in modelos:
                r = self.client.get(reverse('admin:helpdesk_'+modelo._meta.model_name+'_changelist'))
                self.assertIn(r.status_code, (302, 403))
        self.client.force_login(self.admin)
        r = self.client.get(reverse('admin:helpdesk_problema_change', args=[self.problema.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'name="_save"')
        self.assertEqual(self.client.post(reverse('admin:helpdesk_problema_change', args=[self.problema.pk]), {'titulo': 'Forjado'}).status_code, 403)
