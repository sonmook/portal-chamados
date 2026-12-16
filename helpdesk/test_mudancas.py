import csv
import io
from datetime import timedelta, datetime
from unittest.mock import patch

from django.contrib.auth.models import User, Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase, Client, override_settings
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from .models import (Equipe, IntegranteEquipe, LocalAtivo, Ativo, Problema, Chamado,
    Mudanca, RevisaoMudanca, DecisaoMudanca, ExecucaoMudanca, EventoMudanca,
    NotaMudanca, VinculoMudancaProblema, VinculoMudancaAtivo)
from .mudancas import (PLANO, criar_mudanca, editar_mudanca, transicionar_mudanca,
    distribuir_mudanca, vincular_mudanca, registrar_nota_mudanca, permissoes,
    autorizacao_vigente, ConflitoMudanca)
from .user_security import validar_pendencias, validar_administrador
from .forms_equipes import EquipeForm


class MudancasTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('mud.admin', password=None)
        self.criador = User.objects.create_user('mud.autor', is_staff=True)
        self.executor = User.objects.create_user('mud.executor', is_staff=True)
        self.coord = User.objects.create_user('mud.coord', is_staff=True)
        self.membro = User.objects.create_user('mud.membro', is_staff=True)
        self.outro = User.objects.create_user('mud.outro', is_staff=True)
        self.cliente = User.objects.create_user('mud.cliente')
        self.equipe = Equipe.objects.create(nome='Mudanças — Origem')
        self.destino = Equipe.objects.create(nome='Mudanças — Destino')
        for u in (self.criador, self.executor, self.coord, self.membro):
            IntegranteEquipe.objects.create(equipe=self.equipe, usuario=u, coordenador=u == self.coord)
        IntegranteEquipe.objects.create(equipe=self.destino, usuario=self.outro, coordenador=True)
        self.local = LocalAtivo.objects.create(nome='Laboratório mudanças')
        self.ativo = Ativo.objects.create(patrimonio='MUD-TESTE', nome='Roteador simulado', local=self.local, equipe=self.equipe)
        self.prb = Problema.objects.create(titulo='PRB-INTERNO-SIGILOSO', descricao='Investigação privada', sintoma='Sintoma', equipe=self.equipe, criado_por=self.criador)
        self.ticket = Chamado.objects.create(titulo='Chamado preservado', descricao='Fictício', equipe=self.equipe, solicitante=self.cliente)
        self.m = criar_mudanca(self.criador, self.cadastro())

    def cadastro(self, **extras):
        inicio = timezone.now()+timedelta(minutes=5)
        return dict(titulo='Mudança de configuração', objetivo='OBJETIVO-PRIVADO', escopo='Serviço de rede',
            impacto='Interrupção simulada', risco='medio', justificativa_risco='Risco restrito ao laboratório',
            janela_inicio=inicio, janela_fim=inicio+timedelta(hours=1), plano_execucao='Executar etapas fictícias',
            plano_validacao='Três conexões devem funcionar', plano_reversao='Restaurar a configuração anterior',
            irreversibilidade='', equipe=self.equipe, responsavel=self.executor, versao_atual=0, **extras)

    def dados(self, **extras):
        self.m.refresh_from_db()
        return {'versao_atual': self.m.versao, 'intencao': 'registrar_acao', **extras}

    def agir(self, acao, u=None, **extras):
        self.m = transicionar_mudanca(self.m.pk, u or self.criador,
            self.dados(acao=acao, motivo='Motivo fictício validado', **extras))
        return self.m

    def aprovar(self):
        self.agir('submeter')
        self.agir('aprovar', self.coord)

    def iniciar(self):
        self.aprovar()
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio):
            self.agir('iniciar', self.executor)

    def vinculos(self):
        for tipo, alvo in [('problema', self.prb), ('ativo', self.ativo)]:
            self.m, _ = vincular_mudanca(self.m.pk, self.criador, self.dados(motivo='Referência fictícia'), tipo, alvo.pk)

    def test_cadastro_minimo_e_submissao_incompleta(self):
        self.m = criar_mudanca(self.criador, {'titulo': 'Rascunho', 'equipe': self.equipe, 'versao_atual': 0})
        self.assertEqual(self.m.estado, 'planejamento')
        with self.assertRaises(ValidationError):
            self.agir('submeter')
        self.assertFalse(self.m.revisoes.exists())

    def test_cadastro_minimo_sem_executor_redireciona_para_detalhe(self):
        for debug in (False, True):
            for usuario in (self.criador, self.admin):
                with self.subTest(debug=debug, usuario=usuario.username), override_settings(DEBUG=debug):
                    self.client.force_login(usuario)
                    titulo = f'Rascunho sem executor {usuario.username} {debug}'
                    resposta = self.client.post(reverse('criar_mudanca'), {
                        'titulo': titulo, 'equipe': self.equipe.pk, 'versao_atual': 0, 'intencao': 'salvar',
                    }, follow=True)
                    rascunho = Mudanca.objects.get(titulo=titulo)
                    self.assertRedirects(resposta, reverse('detalhe_mudanca', args=[rascunho.pk])+'#conteudo-principal')
                    self.assertContains(resposta, 'Executor: A definir')
                    self.assertEqual(rascunho.estado, 'planejamento')
                    self.assertIsNone(rascunho.responsavel_id)
                    self.assertEqual(rascunho.revisao_numero, 0)
                    self.assertEqual(rascunho.eventos.count(), 1)
                    self.assertFalse(rascunho.revisoes.exists())

    def test_fila_com_executor_ausente_preserva_dados_e_eventos(self):
        rascunho = criar_mudanca(self.criador, {
            'titulo': 'Rascunho sem executor na fila', 'equipe': self.equipe, 'versao_atual': 0,
        })
        dados_antes = list(Mudanca.objects.order_by('pk').values())
        eventos_antes = list(EventoMudanca.objects.order_by('pk').values())
        for debug in (False, True):
            for usuario in (self.criador, self.admin):
                with self.subTest(debug=debug, usuario=usuario.username), override_settings(DEBUG=debug):
                    self.client.force_login(usuario)
                    resposta = self.client.get(reverse('listar_mudancas'))
                    self.assertContains(resposta, 'Sem executor')
                    self.assertContains(resposta, rascunho.titulo)
                    self.assertContains(resposta, self.m.titulo)
                    self.assertEqual(resposta.context['resumo']['total'], 2)
        self.assertEqual(list(Mudanca.objects.order_by('pk').values()), dados_antes)
        self.assertEqual(list(EventoMudanca.objects.order_by('pk').values()), eventos_antes)

    def test_executor_atribuido_mostra_nome_ou_username_no_detalhe_e_fila(self):
        self.client.force_login(self.criador)
        for nome, sobrenome, esperado in (
                ('', '', self.executor.username), ('Técnica', 'QA', 'Técnica QA')):
            self.executor.first_name, self.executor.last_name = nome, sobrenome
            self.executor.save(update_fields=['first_name', 'last_name'])
            for pagina in (reverse('detalhe_mudanca', args=[self.m.pk]), reverse('listar_mudancas')):
                with self.subTest(nome=esperado, pagina=pagina):
                    self.assertContains(self.client.get(pagina), esperado)

    def test_plano_completo_sem_executor_continua_impedindo_submissao(self):
        self.m = criar_mudanca(self.criador, {**self.cadastro(), 'responsavel': None})
        versao_antes, eventos_antes = self.m.versao, self.m.eventos.count()
        with self.assertRaisesMessage(ValidationError, 'executor'):
            self.agir('submeter')
        self.m.refresh_from_db()
        self.assertIsNone(self.m.responsavel_id)
        self.assertEqual(self.m.estado, 'planejamento')
        self.assertEqual(self.m.versao, versao_antes)
        self.assertEqual(self.m.eventos.count(), eventos_antes)
        self.assertFalse(self.m.revisoes.exists())

    def test_aprovacao_revalida_executor_atual(self):
        self.agir('submeter')
        User.objects.filter(pk=self.executor.pk).update(is_active=False)
        with self.assertRaises(ValidationError):
            self.agir('aprovar', self.coord)
        self.assertFalse(DecisaoMudanca.objects.exists())

    def test_limites_texto_e_janela_com_fuso(self):
        for extras in ({'titulo': ' '}, {'titulo': 'x'*201}, {'objetivo': 'x'*10001},
                {'janela_inicio': timezone.now(), 'janela_fim': None},
                {'janela_inicio': datetime(2026, 1, 1), 'janela_fim': datetime(2026, 1, 2)}):
            d = self.cadastro()
            d.update(extras)
            with self.subTest(extras=list(extras)), self.assertRaises(ValidationError):
                criar_mudanca(self.criador, d)

    def test_banco_recusa_janela_parcial_invertida_e_estado_invalido(self):
        for alteracao in ({'janela_fim': None}, {'janela_inicio': None},
                {'janela_fim': self.m.janela_inicio}, {'versao': 0}, {'estado': 'desconhecida'},
                {'estado': 'aprovada', 'revisao_atual': None}):
            with self.subTest(alteracao=alteracao), self.assertRaises(IntegrityError), transaction.atomic():
                Mudanca.objects.filter(pk=self.m.pk).update(**alteracao)

    def test_criacao_exige_equipe_ativa_e_executor_elegivel(self):
        d = self.cadastro()
        d['responsavel'] = self.outro
        with self.assertRaises(ValidationError):
            criar_mudanca(self.admin, d)
        self.equipe.ativa = False
        self.equipe.save(update_fields=['ativa'])
        with self.assertRaises(PermissionDenied):
            criar_mudanca(self.admin, self.cadastro())

    def test_sem_aprovador_independente_bloqueia_submissao(self):
        self.coord.is_active = False
        self.coord.save(update_fields=['is_active'])
        self.m = criar_mudanca(self.admin, {**self.cadastro(), 'responsavel': self.admin})
        with self.assertRaisesMessage(ValidationError, 'aprovador independente'):
            self.agir('submeter', self.admin)

    def test_admin_nao_autoaprova(self):
        self.m = criar_mudanca(self.admin, {**self.cadastro(), 'responsavel': self.admin})
        self.agir('submeter', self.admin)
        with self.assertRaises(PermissionDenied):
            self.agir('aprovar', self.admin)
        self.agir('aprovar', self.coord)
        self.assertEqual(self.m.estado, 'aprovada')

    def test_autor_de_alteracao_nao_aprova_revisao(self):
        self.m, _ = editar_mudanca(self.m.pk, self.coord, self.dados(objetivo='Plano preparado pela coordenação'))
        self.agir('submeter')
        with self.assertRaises(PermissionDenied):
            self.agir('aprovar', self.coord)
        self.agir('aprovar', self.admin)

    def test_executor_e_criador_nao_decidem(self):
        self.agir('submeter')
        for u in (self.executor, self.criador):
            with self.subTest(u=u.username), self.assertRaises(PermissionDenied):
                self.agir('aprovar', u)
        self.assertEqual(DecisaoMudanca.objects.count(), 0)

    def test_irreversibilidade_exige_ciencia(self):
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(irreversibilidade='Sem retorno técnico; contingência descrita'))
        self.agir('submeter')
        with self.assertRaises(ValidationError):
            self.agir('aprovar', self.coord)
        self.agir('aprovar', self.coord, ciencia_irreversibilidade=True)
        self.assertTrue(self.m.revisao_atual.decisao.ciencia_irreversibilidade)

    def test_submissao_congela_plano_e_nova_revisao_nao_reescreve_decisao(self):
        self.vinculos()
        self.aprovar()
        r1 = self.m.revisao_atual
        antigo = r1.plano.copy()
        self.agir('replanejar')
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(objetivo='Plano da segunda revisão'))
        self.agir('submeter')
        r1.refresh_from_db()
        self.assertEqual(r1.plano, antigo)
        self.assertEqual(r1.situacao, 'invalidada')
        self.assertEqual(r1.decisao.resultado, 'aprovada')
        self.assertEqual(self.m.revisao_numero, 2)
        self.assertEqual(self.m.revisao_atual.plano['objetivo'], 'Plano da segunda revisão')
        self.assertEqual(r1.referencias['problemas'], [self.prb.pk])

    def test_reprovacao_retirada_e_retomada_preservam_revisoes(self):
        self.agir('submeter')
        self.agir('reprovar', self.coord)
        self.agir('replanejar')
        self.agir('submeter')
        self.agir('replanejar')
        self.assertEqual(list(self.m.revisoes.order_by('numero').values_list('situacao', flat=True)), ['reprovada', 'retirada'])
        self.assertEqual(DecisaoMudanca.objects.count(), 1)

    def test_aprovada_nao_permite_editar_distribuir_ou_vincular(self):
        self.aprovar()
        for operacao in (
                lambda: editar_mudanca(self.m.pk, self.admin, self.dados(titulo='Alterado')),
                lambda: distribuir_mudanca(self.m.pk, self.admin, self.dados(equipe=self.equipe, responsavel=self.membro, motivo='Troca')),
                lambda: vincular_mudanca(self.m.pk, self.admin, self.dados(motivo='Vínculo'), 'ativo', self.ativo.pk)):
            with self.assertRaises(PermissionDenied):
                operacao()

    def test_janela_futura_para_aprovar_e_fronteiras_do_inicio(self):
        self.agir('submeter')
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio), self.assertRaises(ValidationError):
            self.agir('aprovar', self.coord)
        self.agir('aprovar', self.coord)
        for momento in (self.m.janela_inicio-timedelta(microseconds=1), self.m.janela_fim):
            with self.subTest(momento=momento), patch('helpdesk.mudancas.timezone.now', return_value=momento), self.assertRaises(ValidationError):
                self.agir('iniciar', self.executor)
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio):
            self.agir('iniciar', self.executor)
        self.assertEqual(self.m.estado, 'execucao')

    def test_somente_executor_inicia(self):
        self.aprovar()
        for u in (self.criador, self.admin, self.coord):
            with self.subTest(u=u.username), self.assertRaises(PermissionDenied):
                self.agir('iniciar', u)

    def test_aprovador_revogado_nao_autoriza_inicio(self):
        self.aprovar()
        IntegranteEquipe.objects.filter(usuario=self.coord, equipe=self.equipe).update(coordenador=False)
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio), self.assertRaises(ValidationError):
            self.agir('iniciar', self.executor)
        self.assertEqual(self.m.revisao_atual.decisao.resultado, 'aprovada')

    def test_plano_fora_do_servico_nao_reutiliza_aprovacao(self):
        self.aprovar()
        Mudanca.objects.filter(pk=self.m.pk).update(titulo='Plano divergente')
        self.m.refresh_from_db()
        self.assertFalse(autorizacao_vigente(self.m))
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio), self.assertRaises(ValidationError):
            self.agir('iniciar', self.executor)

    def test_referencia_transferida_ou_baixada_bloqueia_inicio(self):
        self.vinculos()
        self.aprovar()
        Ativo.objects.filter(pk=self.ativo.pk).update(status='baixado')
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio), self.assertRaises(ValidationError):
            self.agir('iniciar', self.executor)

    def test_nota_nao_invalida_aprovacao_mas_tela_antiga_conflita(self):
        self.aprovar()
        versao = self.m.versao
        self.m = registrar_nota_mudanca(self.m.pk, self.membro, self.dados(texto='Nota sem editar plano'))
        self.assertTrue(autorizacao_vigente(self.m))
        with self.assertRaises(ConflitoMudanca):
            transicionar_mudanca(self.m.pk, self.executor, {'acao': 'iniciar', 'motivo': 'Antigo', 'versao_atual': versao})

    def test_conclusao_independente_preserva_todos_os_alvos(self):
        self.vinculos()
        antes = {model.__name__: list(model.objects.values()) for model in (Problema, Ativo, Chamado)}
        self.iniciar()
        with self.assertRaises(ValidationError):
            self.agir('validar', self.executor)
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_fim+timedelta(hours=1)):
            self.agir('validar', self.executor, relato_execucao='Etapas executadas de fato')
        with self.assertRaises(PermissionDenied):
            self.agir('concluir', self.executor, validacao='Teste', resultado_confirmado=True)
        with self.assertRaises(ValidationError):
            self.agir('concluir', self.coord, validacao='Teste')
        self.agir('concluir', self.coord, validacao='Critérios verificados por outra conta', resultado_confirmado=True)
        self.assertEqual(self.m.estado, 'concluida')
        self.assertEqual(self.m.execucao.finalizado_por, self.coord)
        for model in (Problema, Ativo, Chamado):
            self.assertEqual(list(model.objects.values()), antes[model.__name__])

    def test_reversao_exige_relato_validacao_e_aceite_independente(self):
        self.iniciar()
        self.agir('reverter', self.executor)
        with self.assertRaises(ValidationError):
            self.agir('revertida', self.coord, validacao='Restaurado', resultado_confirmado=True)
        self.agir('revertida', self.coord, relato_reversao='Configuração original restaurada', validacao='Serviço original verificado', resultado_confirmado=True)
        self.assertEqual(self.m.estado, 'revertida')

    def test_coordenador_que_atua_na_reversao_nao_aceita_proprio_resultado(self):
        self.iniciar()
        self.agir('reverter', self.coord)
        with self.assertRaises(PermissionDenied):
            self.agir('revertida', self.coord, relato_reversao='Restaurado', validacao='Verificado', resultado_confirmado=True)
        self.agir('revertida', self.admin, relato_reversao='Restaurado', validacao='Verificado', resultado_confirmado=True)

    def test_falha_reversao_registra_impacto_e_encaminhamento(self):
        self.iniciar()
        self.agir('reverter', self.executor)
        with self.assertRaises(ValidationError):
            self.agir('falhou', self.coord, relato_execucao='Interrompida', validacao='Falhou')
        self.agir('falhou', self.coord, relato_execucao='Interrompida', relato_reversao='Reversão tentada sem sucesso',
            validacao='O serviço não retornou', impacto_residual='Indisponibilidade simulada', encaminhamento='Investigar no PRB')
        self.assertEqual(self.m.estado, 'falhou')

    def test_cancelamento_antes_execucao_e_finais_somente_consulta(self):
        self.aprovar()
        self.agir('cancelar')
        self.assertEqual(self.m.revisao_atual.situacao, 'invalidada')
        self.assertFalse(any(v for k, v in permissoes(self.admin, self.m).items() if k != 'consultar'))
        self.client.force_login(self.admin)
        for nome in ('editar_mudanca', 'distribuir_mudanca'):
            self.assertEqual(self.client.get(reverse(nome, args=[self.m.pk])).status_code, 403)

    def test_nao_cancela_nem_transfere_equipe_apos_inicio(self):
        self.iniciar()
        with self.assertRaises(PermissionDenied):
            self.agir('cancelar', self.admin)
        with self.assertRaises(ValidationError):
            distribuir_mudanca(self.m.pk, self.admin, self.dados(equipe=self.destino, responsavel=self.outro, motivo='Troca inválida'))

    def test_passagem_de_executor_preserva_participantes_e_plano(self):
        self.iniciar()
        original = self.m.revisao_atual.plano.copy()
        self.m, _ = distribuir_mudanca(self.m.pk, self.admin, self.dados(equipe=self.equipe, responsavel=self.membro, motivo='Passagem justificada'))
        self.assertEqual(self.m.revisao_atual.plano, original)
        self.assertEqual(set(self.m.execucao.participantes.values_list('usuario_id', flat=True)), {self.executor.pk, self.membro.pk})
        self.agir('validar', self.membro, relato_execucao='Concluído após passagem')
        for u in (self.executor, self.membro):
            with self.assertRaises(PermissionDenied):
                self.agir('concluir', u, validacao='Verificado', resultado_confirmado=True)
        self.agir('concluir', self.coord, validacao='Verificado', resultado_confirmado=True)

    def test_vinculos_unicos_sem_evento_duplicado_e_revisao_preservada(self):
        self.vinculos()
        total = self.m.eventos.count()
        self.m, mudou = vincular_mudanca(self.m.pk, self.criador, self.dados(motivo='Repetição'), 'ativo', self.ativo.pk)
        self.assertFalse(mudou)
        self.assertEqual(self.m.eventos.count(), total)
        self.agir('submeter')
        revisao = self.m.revisao_atual
        self.agir('replanejar')
        self.m, _ = vincular_mudanca(self.m.pk, self.criador, self.dados(motivo='Remover'), 'ativo', self.ativo.pk, remover=True)
        self.m, _ = vincular_mudanca(self.m.pk, self.criador, self.dados(motivo='Reativar'), 'ativo', self.ativo.pk)
        self.assertEqual(VinculoMudancaAtivo.objects.filter(mudanca=self.m).count(), 1)
        self.assertEqual(revisao.referencias['ativos'][0]['ativo_id'], self.ativo.pk)

    def test_alvos_alheios_e_baixados_nao_sao_relacionados(self):
        Ativo.objects.filter(pk=self.ativo.pk).update(equipe=self.destino)
        with self.assertRaises(ValidationError):
            vincular_mudanca(self.m.pk, self.admin, self.dados(motivo='Alheio'), 'ativo', self.ativo.pk)
        Ativo.objects.filter(pk=self.ativo.pk).update(equipe=self.equipe, status='baixado')
        with self.assertRaises(ValidationError):
            vincular_mudanca(self.m.pk, self.admin, self.dados(motivo='Baixado'), 'ativo', self.ativo.pk)

    def test_referencias_redigidas_em_revisoes_eventos_e_seletores(self):
        self.vinculos()
        self.agir('submeter')
        self.agir('replanejar')
        Problema.objects.filter(pk=self.prb.pk).update(equipe=self.destino)
        Ativo.objects.filter(pk=self.ativo.pk).update(equipe=self.destino)
        self.client.force_login(self.criador)
        r = self.client.get(reverse('detalhe_mudanca', args=[self.m.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Referência indisponível')
        self.assertNotContains(r, 'PRB-INTERNO-SIGILOSO')
        self.assertNotContains(r, reverse('detalhe_ativo', args=[self.ativo.pk]))
        self.assertContains(r, 'MUD-TESTE')

    def test_outra_equipe_solicitante_inativo_e_membro_nao_mutam(self):
        for u in (self.outro, self.cliente):
            self.client.force_login(u)
            self.assertEqual(self.client.get(reverse('detalhe_mudanca', args=[self.m.pk])).status_code, 404)
            self.assertIn(self.client.get(reverse('listar_mudancas')).status_code, (200, 403))
        self.client.force_login(self.membro)
        self.assertEqual(self.client.get(reverse('editar_mudanca', args=[self.m.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse('acao_mudanca', args=[self.m.pk]), self.dados(acao='submeter', motivo='Indevido')).status_code, 403)
        self.membro.is_active = False
        self.membro.save(update_fields=['is_active'])
        with self.assertRaises(PermissionDenied):
            registrar_nota_mudanca(self.m.pk, self.membro, self.dados(texto='Indevido'))

    def test_post_csrf_exigidos_e_get_sem_efeito(self):
        self.client.force_login(self.criador)
        self.assertEqual(self.client.get(reverse('acao_mudanca', args=[self.m.pk])).status_code, 405)
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.criador)
        self.assertEqual(c.post(reverse('acao_mudanca', args=[self.m.pk]), self.dados(acao='cancelar', motivo='Sem CSRF')).status_code, 403)
        self.m.refresh_from_db()
        self.assertEqual(self.m.estado, 'planejamento')

    def test_pagina_antiga_preserva_preenchimento_e_nao_sobrescreve(self):
        anterior = self.m.versao
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(titulo='Plano atual'))
        self.client.force_login(self.criador)
        r = self.client.post(reverse('editar_mudanca', args=[self.m.pk]), {'titulo': 'Texto da tela antiga', 'versao_atual': anterior, 'intencao': 'salvar'})
        self.assertEqual(r.status_code, 409)
        self.assertContains(r, 'Texto da tela antiga', status_code=409)
        self.m.refresh_from_db()
        self.assertEqual(self.m.titulo, 'Plano atual')

    def test_falha_auditoria_reverte_decisao_e_estado(self):
        self.agir('submeter')
        versao = self.m.versao
        with patch('helpdesk.mudancas.registrar', side_effect=RuntimeError('auditoria indisponível')), self.assertRaises(RuntimeError):
            self.agir('aprovar', self.coord)
        self.m.refresh_from_db()
        self.assertEqual(self.m.estado, 'aprovacao')
        self.assertEqual(self.m.versao, versao)
        self.assertFalse(DecisaoMudanca.objects.exists())
        self.assertEqual(self.m.revisao_atual.situacao, 'pendente')

    def test_sem_mudanca_nao_cria_versao_ou_evento(self):
        v = self.m.versao
        m, mudou = editar_mudanca(self.m.pk, self.criador, self.dados(titulo=self.m.titulo))
        self.assertFalse(mudou)
        self.assertEqual(m.versao, v)
        self.iniciar()
        self.agir('relato', self.executor, relato_execucao='Fato registrado')
        v = self.m.versao
        self.agir('relato', self.executor, relato_execucao='Fato registrado')
        self.assertEqual(self.m.versao, v)

    def test_pendencias_usuario_e_equipe_protegidas(self):
        with self.assertRaises(ValidationError):
            validar_pendencias(self.executor.pk, False, True)
        form = EquipeForm({'nome': self.equipe.nome, 'ativa': True, 'integrantes': [self.criador.pk, self.coord.pk],
            'coordenadores': [self.coord.pk], 'versao_atual': self.equipe.versao}, instance=self.equipe)
        self.assertFalse(form.is_valid())
        self.assertIn('integrantes', form.errors)
        self.agir('cancelar')
        validar_pendencias(self.executor.pk, False, True)

    def test_executor_admin_externo_precisa_redistribuir_para_perder_papel(self):
        self.m, _ = distribuir_mudanca(self.m.pk, self.admin, self.dados(equipe=self.equipe, responsavel=self.admin, motivo='Executor administrativo'))
        with self.assertRaises(ValidationError):
            validar_administrador(self.admin.pk, True, True, False)

    def test_csv_admin_recorte_todos_registros_e_textos_literais(self):
        for n in range(22):
            criar_mudanca(self.criador, {**self.cadastro(), 'titulo': '=TESTE '+str(n)})
        self.client.force_login(self.admin)
        r = self.client.get(reverse('exportar_mudancas'), {'q': '=TESTE'})
        self.assertEqual(r.status_code, 200)
        linhas = list(csv.reader(io.StringIO(r.content.decode('utf-8-sig')), delimiter=';'))
        self.assertEqual(len(linhas), 23)
        self.assertTrue(all(l[1].startswith('\t=TESTE') for l in linhas[1:]))
        self.assertNotIn('OBJETIVO-PRIVADO', r.content.decode('utf-8'))
        self.assertIn('no-store', r['Cache-Control'])
        self.client.force_login(self.coord)
        self.assertEqual(self.client.get(reverse('exportar_mudancas')).status_code, 403)

    def test_filtros_invalidos_e_contadores_sem_confundir_revisoes(self):
        self.aprovar()
        self.agir('replanejar')
        self.agir('submeter')
        self.client.force_login(self.admin)
        r = self.client.get(reverse('listar_mudancas'), {'q': f'MUD #{self.m.pk}'})
        self.assertEqual(r.context['resumo']['total'], 1)
        self.assertEqual(r.context['resumo']['planejamento'], 1)
        self.assertEqual(self.client.get(reverse('exportar_mudancas'), {'inicio_de': '2026-12-10', 'inicio_ate': '2026-12-01'}).status_code, 400)

    def test_admin_somente_consulta_mesmo_com_permissoes_django(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('admin:helpdesk_mudanca_change', args=[self.m.pk])).status_code, 200)
        self.assertEqual(self.client.post(reverse('admin:helpdesk_mudanca_change', args=[self.m.pk]), {'titulo': 'Indevido'}).status_code, 403)
        self.assertEqual(self.client.get(reverse('admin:helpdesk_mudanca_add')).status_code, 403)
        self.membro.user_permissions.add(Permission.objects.get(codename='view_mudanca'))
        self.client.force_login(self.membro)
        self.assertEqual(self.client.get(reverse('admin:helpdesk_mudanca_change', args=[self.m.pk])).status_code, 403)

    def test_formularios_renderizam_e_textos_nao_executam_html(self):
        self.client.force_login(self.criador)
        for nome, args in [('criar_mudanca', []), ('editar_mudanca', [self.m.pk]), ('detalhe_mudanca', [self.m.pk])]:
            self.assertEqual(self.client.get(reverse(nome, args=args)).status_code, 200)
        self.m = registrar_nota_mudanca(self.m.pk, self.criador, self.dados(texto='<script>alert(1)</script>'))
        r = self.client.get(reverse('detalhe_mudanca', args=[self.m.pk]))
        self.assertContains(r, '&lt;script&gt;')
        self.assertNotContains(r, '<script>alert(1)</script>')

    def test_transferencia_revoga_acesso_e_preserva_revisao(self):
        self.agir('submeter')
        self.agir('replanejar')
        self.m, _ = distribuir_mudanca(self.m.pk, self.admin, self.dados(equipe=self.destino, responsavel=self.outro, motivo='Nova equipe'))
        self.client.force_login(self.criador)
        self.assertEqual(self.client.get(reverse('detalhe_mudanca', args=[self.m.pk])).status_code, 404)
        self.client.force_login(self.outro)
        self.assertEqual(self.client.get(reverse('detalhe_mudanca', args=[self.m.pk])).status_code, 200)
        self.assertEqual(self.m.revisoes.count(), 1)
