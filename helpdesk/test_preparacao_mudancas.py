from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone

from . import models, test_mudancas as casos
from .mudancas import avaliar_prontidao, editar_mudanca, ConflitoMudanca


class PreparacaoMudancasTests(TestCase):
    setUp = casos.MudancasTests.setUp
    cadastro = casos.MudancasTests.cadastro
    dados = casos.MudancasTests.dados
    agir = casos.MudancasTests.agir
    aprovar = casos.MudancasTests.aprovar
    iniciar = casos.MudancasTests.iniciar
    vinculos = casos.MudancasTests.vinculos

    def retrato(self):
        nomes = ('Mudanca', 'EventoMudanca', 'RevisaoMudanca', 'DecisaoMudanca', 'ExecucaoMudanca',
            'ParticipanteExecucaoMudanca', 'NotaMudanca', 'VinculoMudancaProblema', 'VinculoMudancaAtivo',
            'Chamado', 'Problema', 'Ativo')
        return {n: list(getattr(models, n).objects.order_by('pk').values()) for n in nomes}

    def detalhe(self, usuario=None):
        self.client.force_login(usuario or self.criador)
        return self.client.get(reverse('detalhe_mudanca', args=[self.m.pk]))

    def carregar(self, dados, *, distribuir=False, usuario=None):
        self.client.force_login(usuario or self.admin)
        url = reverse('distribuir_mudanca', args=[self.m.pk]) if distribuir else reverse('criar_mudanca')
        return self.client.post(url, {'intencao': 'carregar_executores', **dados})

    def test_checklist_agrega_pendencias_sem_escrita_e_transicao_usa_mesmas_regras(self):
        models.Mudanca.objects.filter(pk=self.m.pk).update(**{c: '' for c in (
            'objetivo', 'escopo', 'impacto', 'risco', 'justificativa_risco', 'plano_execucao', 'plano_validacao', 'plano_reversao')},
            janela_inicio=None, janela_fim=None, responsavel=None)
        models.User.objects.filter(pk__in=[self.admin.pk, self.coord.pk]).update(is_active=False)
        self.m.refresh_from_db()
        antes = self.retrato()
        avaliacao = avaliar_prontidao(self.m)
        self.assertEqual([i['codigo'] for i in avaliacao['pendencias']], ['objetivo', 'escopo', 'impacto',
            'risco', 'justificativa_risco', 'plano_execucao', 'plano_validacao', 'plano_reversao', 'janela', 'executor', 'aprovador'])
        with self.assertRaises(ValidationError) as erro:
            self.agir('submeter')
        self.assertEqual(erro.exception.messages, [i['mensagem'] for i in avaliacao['pendencias']])
        self.assertEqual(self.retrato(), antes)

    def test_instante_unico_e_limite_exato_da_janela(self):
        instante = self.m.janela_inicio - timedelta(microseconds=1)
        with patch('helpdesk.mudancas.timezone.now', return_value=instante) as relogio:
            self.assertTrue(avaliar_prontidao(self.m)['pronto'])
            self.assertEqual(relogio.call_count, 1)
        a = avaliar_prontidao(self.m, agora=self.m.janela_inicio)
        self.assertEqual([i['codigo'] for i in a['pendencias']], ['janela'])

    def test_checklist_mostra_versao_instante_e_links_somente_autorizados(self):
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(objetivo=''))
        r = self.detalhe()
        self.assertContains(r, 'Planejamento salvo · Registro 2')
        self.assertContains(r, reverse('editar_mudanca', args=[self.m.pk]) + '#id_objetivo')
        self.assertContains(r, 'Submissão indisponível')
        self.assertContains(r, '<option value="submeter" disabled>', html=False)
        r = self.detalhe(self.membro)
        self.assertContains(r, 'Prontidão para submeter')
        self.assertNotContains(r, reverse('editar_mudanca', args=[self.m.pk]))
        self.assertNotContains(r, 'name="acao"')

    def test_pronto_nao_lista_candidatos_e_get_nao_altera_dados(self):
        self.client.force_login(self.criador)
        antes = self.retrato()
        r = self.client.get(reverse('detalhe_mudanca', args=[self.m.pk]))
        self.assertContains(r, 'Pronto para submeter.')
        self.assertNotContains(r, '<option value="submeter" disabled>')
        self.assertNotContains(r, self.coord.username)
        self.assertNotContains(r, self.admin.username)
        self.assertEqual(antes, self.retrato())

    def test_pendencias_nao_preselecionam_cancelamento_e_acao_e_explicita(self):
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(objetivo=''))
        r = self.detalhe()
        self.assertContains(r, '<option value="" selected>Selecione uma ação</option>')
        self.assertContains(r, '<option value="submeter" disabled>')
        antes = self.retrato()
        r = self.client.post(reverse('acao_mudanca', args=[self.m.pk]), self.dados(motivo='Pretendia submeter'))
        self.assertEqual(r.status_code, 400)
        self.assertEqual(antes, self.retrato())
        self.m.refresh_from_db()
        self.assertEqual(self.m.estado, 'planejamento')

    def test_independencia_exclui_autores_criador_executor_inativos(self):
        models.User.objects.filter(pk=self.admin.pk).update(is_active=False)
        models.Mudanca.objects.filter(pk=self.m.pk).update(autores_plano=[self.coord.pk])
        self.m.refresh_from_db()
        self.assertFalse(avaliar_prontidao(self.m)['pronto'])
        models.Mudanca.objects.filter(pk=self.m.pk).update(autores_plano=[self.criador.pk])
        self.m.refresh_from_db()
        self.assertTrue(avaliar_prontidao(self.m)['pronto'])

    def test_post_direto_apos_perder_aprovador_nao_cria_revisao(self):
        self.detalhe()
        models.User.objects.filter(pk__in=[self.admin.pk, self.coord.pk]).update(is_active=False)
        antes = self.retrato()
        r = self.client.post(reverse('acao_mudanca', args=[self.m.pk]), self.dados(acao='submeter', motivo='Enviar'))
        self.assertContains(r, 'Não existe aprovador independente elegível', status_code=400)
        self.assertEqual(self.retrato(), antes)

    def test_post_apos_janela_ou_referencia_mudar_reavalia_sem_efeitos(self):
        self.vinculos()
        self.detalhe()
        models.Ativo.objects.filter(pk=self.ativo.pk).update(equipe=self.destino)
        antes = self.retrato()
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio):
            with self.assertRaises(ValidationError) as erro:
                self.agir('submeter')
        self.assertTrue(any('janela futura' in m for m in erro.exception.messages))
        self.assertTrue(any('Referências mudaram' in m for m in erro.exception.messages))
        self.assertEqual(self.retrato(), antes)

    def test_situacao_fora_de_planejamento_nao_oferece_checklist(self):
        self.agir('submeter')
        self.assertFalse(avaliar_prontidao(self.m)['pronto'])
        self.assertNotContains(self.detalhe(), 'id="prontidao-mud"')

    def test_carregar_cadastro_preserva_invalidos_texto_longo_e_escape_sem_escrita(self):
        dados = dict(equipe=self.destino.pk, responsavel=self.executor.pk, versao_atual=0,
            titulo='T' * 201, objetivo='<script>ficticio</script>\n' + 'X' * 10001,
            risco='alto', justificativa_risco='  Ensaio\ncom linhas  ', janela_inicio='data inválida', janela_fim='outro valor')
        antes = self.retrato()
        r = self.carregar(dados)
        self.assertEqual(r.status_code, 200)
        form = r.context['form']
        self.assertFalse(form.errors)
        for campo in dados.keys() - {'responsavel'}:
            self.assertEqual(str(form.data[campo]), str(dados[campo]))
        self.assertEqual(form.data['responsavel'], '')
        self.assertContains(r, '&lt;script&gt;ficticio&lt;/script&gt;')
        self.assertContains(r, 'type="text" name="janela_inicio" value="data inválida"')
        self.assertContains(r, 'formnovalidate')
        self.assertContains(r, 'Seu preenchimento será mantido')
        self.assertEqual(antes, self.retrato())

    def test_carregar_preserva_executor_elegivel_em_ambas_equipes(self):
        for distribuir in (False, True):
            with self.subTest(distribuir=distribuir):
                dados = dict(equipe=self.destino.pk, responsavel=self.admin.pk,
                    versao_atual=self.m.versao if distribuir else 0, motivo='  Motivo\ncom linhas  ')
                antes = self.retrato()
                r = self.carregar(dados, distribuir=distribuir)
                self.assertEqual(r.status_code, 200)
                self.assertEqual(str(r.context['form'].data['responsavel']), str(self.admin.pk))
                self.assertEqual(r.context['form'].data['motivo'], dados['motivo'])
                self.assertEqual(antes, self.retrato())

    def test_carregar_distribuicao_preserva_motivo_e_limpa_so_executor(self):
        antes = self.retrato()
        dados = dict(equipe=self.destino.pk, responsavel=self.executor.pk, versao_atual=self.m.versao,
            motivo='<img src=x>\n' + 'M' * 2001)
        r = self.carregar(dados, distribuir=True)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context['form'].data['motivo'], dados['motivo'])
        self.assertEqual(r.context['form'].data['responsavel'], '')
        self.assertContains(r, '&lt;img src=x&gt;')
        self.assertEqual(antes, self.retrato())

    def test_carregar_equipe_alheia_inativa_ou_invalida_nao_vaza_executores(self):
        self.destino.ativa = False
        self.destino.save(update_fields=['ativa'])
        for equipe in (self.destino.pk, 'invalida', 999999):
            with self.subTest(equipe=equipe):
                antes = self.retrato()
                r = self.carregar(dict(equipe=equipe, versao_atual=0, objetivo='Texto mantido'), usuario=self.criador)
                self.assertContains(r, 'Texto mantido', status_code=400)
                self.assertNotContains(r, self.outro.username, status_code=400)
                self.assertFalse(r.context['form'].fields['responsavel'].queryset.exists())
                self.assertEqual(antes, self.retrato())

    def test_carregar_versao_antiga_nao_renova_token_ou_grava(self):
        antigo = self.m.versao
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(titulo='Atual'))
        antes = self.retrato()
        r = self.carregar(dict(equipe=self.equipe.pk, responsavel=self.executor.pk,
            versao_atual=antigo, motivo='Motivo mantido'), distribuir=True)
        self.assertContains(r, 'Motivo mantido', status_code=409)
        self.assertEqual(int(r.context['form'].data['versao_atual']), antigo)
        self.assertEqual(antes, self.retrato())

    def test_intencao_ausente_ou_invalida_nunca_salva(self):
        self.client.force_login(self.criador)
        for intencao in (None, 'inexistente'):
            dados = dict(titulo='Não gravar', equipe=self.equipe.pk, versao_atual=0)
            if intencao:
                dados['intencao'] = intencao
            antes = self.retrato()
            self.assertEqual(self.client.post(reverse('criar_mudanca'), dados).status_code, 400)
            self.assertEqual(antes, self.retrato())

    def test_salvar_explicito_revalida_executor_forjado(self):
        self.client.force_login(self.criador)
        antes = self.retrato()
        r = self.client.post(reverse('criar_mudanca'), dict(intencao='salvar', titulo='Não gravar',
            equipe=self.equipe.pk, responsavel=self.outro.pk, versao_atual=0))
        self.assertEqual(r.status_code, 400)
        self.assertEqual(antes, self.retrato())

    def test_carregar_durante_execucao_nao_permite_trocar_equipe(self):
        self.iniciar()
        antes = self.retrato()
        r = self.carregar(dict(equipe=self.destino.pk, responsavel=self.outro.pk,
            motivo='Não transferir', versao_atual=self.m.versao), distribuir=True)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(antes, self.retrato())

    def test_carregar_exige_csrf_e_autorizacao_atual(self):
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.admin)
        antes = self.retrato()
        self.assertEqual(c.post(reverse('criar_mudanca'), {'intencao': 'carregar_executores'}).status_code, 403)
        for usuario in (self.cliente, self.outro):
            self.client.force_login(usuario)
            self.assertEqual(self.client.post(reverse('distribuir_mudanca', args=[self.m.pk]),
                dict(intencao='carregar_executores', equipe=self.equipe.pk, versao_atual=self.m.versao)).status_code, 404)
        self.assertEqual(antes, self.retrato())

    def test_historico_mostra_rotulos_sem_internos_e_sem_regravar(self):
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(impacto='Impacto novo', plano_validacao='Validar novamente'))
        antes = self.retrato()
        r = self.detalhe()
        self.assertContains(r, '<strong>Campos alterados:</strong> Impacto previsto; Plano de validação')
        self.assertNotContains(r, 'autores_plano')
        self.assertEqual(antes, self.retrato())
        v = self.m.versao
        _, mudou = editar_mudanca(self.m.pk, self.criador, self.dados(impacto='Impacto novo', plano_validacao='Validar novamente'))
        self.assertFalse(mudou)
        self.assertEqual(self.m.versao, v)
        self.assertEqual(antes, self.retrato())

    def test_historico_legado_vazio_desconhecido_e_cadastro_nao_inventa_campos(self):
        for numero, marcadores in enumerate(({}, {'<script>': {'alterado': True}}, [], {'objetivo': 'desconhecido'}), 2):
            models.EventoMudanca.objects.create(mudanca=self.m, autor=self.criador, acao='planejamento',
                versao=numero, alteracoes=marcadores)
        models.Mudanca.objects.filter(pk=self.m.pk).update(versao=5)
        antes = self.retrato()
        r = self.detalhe()
        self.assertContains(r, 'A lista de campos alterados não está disponível neste registro.', count=4)
        self.assertNotContains(r, '<strong>Campos alterados:</strong>')
        self.assertNotContains(r, '<script>')
        self.assertEqual(antes, self.retrato())

    def test_historico_paginado_preserva_eventos_legados(self):
        models.EventoMudanca.objects.bulk_create([models.EventoMudanca(mudanca=self.m, autor=self.criador,
            acao='planejamento', versao=n, alteracoes={'objetivo': {'alterado': True}}) for n in range(2, 33)])
        models.Mudanca.objects.filter(pk=self.m.pk).update(versao=32)
        self.client.force_login(self.criador)
        antes = self.retrato()
        r = self.client.get(reverse('detalhe_mudanca', args=[self.m.pk]), {'eventos_page': 2})
        self.assertEqual(r.context['eventos_mud'].number, 2)
        self.assertContains(r, 'Campos alterados:')
        self.assertEqual(antes, self.retrato())

    def test_checklist_e_historico_nao_ampliam_acesso_apos_transferencia(self):
        from .mudancas import distribuir_mudanca
        distribuir_mudanca(self.m.pk, self.admin, self.dados(equipe=self.destino,
            responsavel=self.outro, motivo='Transferência fictícia'))
        self.assertEqual(self.detalhe().status_code, 404)
        self.assertEqual(self.detalhe(self.outro).status_code, 200)
