from copy import deepcopy
from datetime import timedelta, timezone as dt_timezone
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import connection
from django.test import TestCase, Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from . import models, test_mudancas as casos
from .mudancas import (avaliar_inicio, avaliar_dados_acao, requisitos_acao, editar_mudanca,
    distribuir_mudanca, registrar_nota_mudanca, transicionar_mudanca)
from .revisao_mudancas import comparar_revisoes


class ExecucaoRevisoesTests(TestCase):
    setUp = casos.MudancasTests.setUp
    cadastro = casos.MudancasTests.cadastro
    dados = casos.MudancasTests.dados
    agir = casos.MudancasTests.agir
    aprovar = casos.MudancasTests.aprovar
    iniciar = casos.MudancasTests.iniciar
    vinculos = casos.MudancasTests.vinculos

    def retrato(self):
        nomes = ('Mudanca', 'RevisaoMudanca', 'DecisaoMudanca', 'ExecucaoMudanca',
            'ParticipanteExecucaoMudanca', 'EventoMudanca', 'NotaMudanca', 'VinculoMudancaProblema',
            'VinculoMudancaAtivo', 'Chamado', 'Problema', 'Ativo')
        return {n: list(getattr(models, n).objects.order_by('pk').values()) for n in nomes}

    def detalhe(self, usuario=None):
        self.client.force_login(usuario or self.executor)
        return self.client.get(reverse('detalhe_mudanca', args=[self.m.pk]))

    def post(self, acao, *, usuario=None, intencao='registrar_acao', **campos):
        self.client.force_login(usuario or self.executor)
        dados = self.dados(acao=acao, **{'motivo': 'Motivo fictício', **campos})
        dados.pop('intencao', None)
        if intencao is not None:
            dados['intencao'] = intencao
        return self.client.post(reverse('acao_mudanca', args=[self.m.pk]), dados)

    def duas_revisoes(self):
        self.aprovar()
        self.agir('replanejar')
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(objetivo='Objetivo da segunda revisão'))
        self.aprovar()
        return list(self.m.revisoes.order_by('numero'))

    def comparacao(self, usuario=None, **parametros):
        self.client.force_login(usuario or self.criador)
        return self.client.get(reverse('comparar_revisoes_mudanca', args=[self.m.pk]), parametros)

    def test_inicio_fronteiras_e_instante_unico_sem_gravar(self):
        self.aprovar()
        antes = self.retrato()
        for instante, estado, pronto in (
                (self.m.janela_inicio-timedelta(microseconds=1), 'futura', False),
                (self.m.janela_inicio, 'aberta', True),
                (self.m.janela_fim-timedelta(microseconds=1), 'aberta', True),
                (self.m.janela_fim, 'encerrada', False)):
            with self.subTest(estado=estado, instante=instante):
                a = avaliar_inicio(self.m, agora=instante)
                self.assertEqual((a['janela'], a['pronto']), (estado, pronto))
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio) as relogio:
            self.assertTrue(avaliar_inicio(self.m)['pronto'])
            self.assertEqual(relogio.call_count, 1)
        self.assertEqual(self.retrato(), antes)

    def test_inicio_mostra_permissao_separada_de_prontidao(self):
        self.aprovar()
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio):
            r = self.detalhe(self.membro)
            self.assertContains(r, 'As condições da mudança permitem iniciar.')
            self.assertContains(r, 'Somente o executor atual autorizado pode iniciar.')
            self.assertNotContains(r, '<option value="iniciar"')
            self.assertNotContains(r, 'Rever autorização ou retornar ao planejamento')
        r = self.detalhe()
        self.assertContains(r, 'A janela ainda não abriu.')
        self.assertContains(r, '<option value="iniciar" disabled>')
        self.assertContains(r, 'Atualizar avaliação de início')

    def test_inicio_post_direto_reavalia_e_nao_cria_execucao_antecipada(self):
        self.aprovar()
        antes = self.retrato()
        self.assertContains(self.post('iniciar'), 'Inicie somente dentro da janela aprovada.', status_code=400)
        self.assertEqual(self.retrato(), antes)
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio):
            self.assertEqual(self.post('iniciar').status_code, 302)
        self.assertEqual(models.ExecucaoMudanca.objects.count(), 1)

    def test_inicio_revoga_aprovador_executor_e_referencia(self):
        self.vinculos()
        self.aprovar()
        models.User.objects.filter(pk=self.coord.pk).update(is_active=False)
        models.Ativo.objects.filter(pk=self.ativo.pk).update(equipe=self.destino)
        models.User.objects.filter(pk=self.executor.pk).update(is_active=False)
        self.m.refresh_from_db()
        antes = self.retrato()
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio):
            a = avaliar_inicio(self.m)
            self.assertEqual({i['codigo'] for i in a['pendencias']}, {'autorizacao', 'executor', 'referencias'})
        self.assertEqual(antes, self.retrato())

    def test_preparar_preserva_invalidos_confirmacoes_e_versao_sem_servico(self):
        self.iniciar()
        self.client.force_login(self.executor)
        dados = self.dados(acao='concluir', intencao='preparar_acao', motivo=' M\n'+'X'*2001,
            relato_execucao='<script>falso</script>\n'+'Y'*10001, validacao='  Texto\ncom linhas  ',
            relato_reversao=' R ', impacto_residual=' I ', encaminhamento=' E ', resultado_confirmado='on')
        antes = self.retrato()
        # Concluir não é autorizado ao executor, nem mesmo para preparar.
        r = self.client.post(reverse('acao_mudanca', args=[self.m.pk]), dados)
        self.assertEqual(r.status_code, 400)
        self.assertNotIn('concluir', dict(r.context['acao_form'].fields['acao'].choices))
        dados['acao'] = 'validar'
        with patch('helpdesk.views_mudancas.transicionar_mudanca') as gravar:
            r = self.client.post(reverse('acao_mudanca', args=[self.m.pk]), dados)
            gravar.assert_not_called()
        self.assertEqual(r.status_code, 200)
        form = r.context['acao_form']
        self.assertFalse(form.errors)
        for campo, valor in dados.items():
            self.assertEqual(str(form.data[campo]), str(valor))
        self.assertContains(r, '&lt;script&gt;falso&lt;/script&gt;')
        self.assertContains(r, 'Outros registros e confirmações')
        self.assertEqual(antes, self.retrato())

    def test_preparacao_nao_exige_motivo_nem_relato(self):
        self.iniciar()
        r = self.post('validar', intencao='preparar_acao', motivo='')
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.context['acao_form'].errors)
        self.assertContains(r, 'Requisitos da ação escolhida')
        self.assertContains(r, 'Exigido nesta ação')

    def test_intencao_ausente_desconhecida_ou_antiga_nao_grava(self):
        self.iniciar()
        for intencao in (None, 'salvar', 'forjada'):
            with self.subTest(intencao=intencao):
                antes = self.retrato()
                self.assertContains(self.post('validar', intencao=intencao, relato_execucao='Fictício'),
                    'Escolha Preparar ação ou Registrar ação', status_code=400)
                self.assertEqual(antes, self.retrato())

    def test_preparar_versao_antiga_preserva_textos_e_retorna_409(self):
        self.iniciar()
        self.client.force_login(self.executor)
        dados = self.dados(acao='relato', intencao='preparar_acao', motivo='MANTER', relato_execucao='NÃO PERDER')
        self.m = registrar_nota_mudanca(self.m.pk, self.criador, self.dados(texto='Concorrente'))
        antes = self.retrato()
        r = self.client.post(reverse('acao_mudanca', args=[self.m.pk]), dados)
        self.assertContains(r, 'NÃO PERDER', status_code=409)
        self.assertEqual(str(r.context['acao_form'].data['versao_atual']), str(dados['versao_atual']))
        self.assertEqual(antes, self.retrato())

    def test_preparacao_exige_csrf_e_acesso(self):
        self.iniciar()
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.executor)
        self.assertEqual(c.post(reverse('acao_mudanca', args=[self.m.pk]), self.dados(
            acao='relato', intencao='preparar_acao')).status_code, 403)
        for u in (self.outro, self.cliente):
            self.assertEqual(self.post('relato', usuario=u, intencao='preparar_acao').status_code, 404)

    def test_dominio_e_form_agregam_pendencias_sem_efeito_parcial(self):
        self.iniciar()
        self.agir('reverter', self.executor)
        antes = self.retrato()
        dados = self.dados(acao='falhou', motivo='Falha fictícia')
        with self.assertRaises(ValidationError) as erro:
            transicionar_mudanca(self.m.pk, self.coord, dados)
        campos = {'relato_execucao', 'validacao', 'relato_reversao', 'impacto_residual', 'encaminhamento'}
        self.assertEqual(set(erro.exception.message_dict), campos)
        r = self.post('falhou', usuario=self.coord)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.context['acao_form'].errors), campos)
        self.assertEqual(antes, self.retrato())

    def test_relato_vazio_preserva_salvo_espacos_invalidos_e_noop(self):
        self.iniciar()
        self.agir('relato', self.executor, relato_execucao='Relato anterior')
        antes = self.retrato()
        r = self.post('relato', relato_execucao='')
        self.assertEqual(r.status_code, 302)
        self.assertEqual(antes, self.retrato())
        r = self.post('relato', relato_execucao='   ')
        self.assertEqual(r.status_code, 400)
        self.assertIn('relato_execucao', r.context['acao_form'].errors)
        self.assertEqual(antes, self.retrato())
        self.assertEqual(self.post('validar', relato_execucao='').status_code, 302)
        self.m.refresh_from_db()
        self.assertEqual(self.m.estado, 'validacao')
        self.assertEqual(self.m.execucao.relato_execucao, 'Relato anterior')

    def test_matriz_nao_acrescenta_exigencias_as_acoes(self):
        self.iniciar()
        self.assertEqual(requisitos_acao(self.m, 'reverter'), ['motivo'])
        self.assertNotIn('resultado_confirmado', requisitos_acao(self.m, 'validar'))
        self.assertNotIn('resultado_confirmado', requisitos_acao(self.m, 'falhou'))
        self.assertNotIn('relato_reversao', requisitos_acao(self.m, 'falhou'))
        self.agir('reverter', self.executor)
        self.assertIn('relato_reversao', requisitos_acao(self.m, 'falhou'))
        self.assertNotIn('relato_execucao', requisitos_acao(self.m, 'revertida'))
        self.assertEqual(self.post('revertida', usuario=self.coord, validacao='Restauração conferida',
            relato_reversao='Cópia restaurada', resultado_confirmado=True).status_code, 302)

    def test_falha_nao_exige_confirmacao_de_sucesso(self):
        self.iniciar()
        r = self.post('falhou', usuario=self.coord, relato_execucao='Tentativa registrada', validacao='Falha conferida',
            impacto_residual='Indisponível', encaminhamento='Investigar')
        self.assertEqual(r.status_code, 302)
        self.m.refresh_from_db()
        self.assertEqual(self.m.estado, 'falhou')

    def test_preparar_e_aceitar_respeitam_participante_apos_reversao(self):
        self.iniciar()
        self.agir('reverter', self.coord)
        antes = self.retrato()
        self.assertEqual(self.post('revertida', usuario=self.coord, intencao='preparar_acao').status_code, 403)
        self.assertEqual(antes, self.retrato())

    def test_resumo_finais_sem_backfill_e_cancelada_sem_execucao(self):
        self.iniciar()
        self.agir('reverter', self.executor)
        self.agir('revertida', self.coord, relato_reversao='Restauração fictícia', validacao='Conferida', resultado_confirmado=True)
        antes = self.retrato()
        r = self.detalhe()
        self.assertContains(r, 'Resultado Revertida')
        self.assertContains(r, 'Encerramento')
        self.assertContains(r, 'Envio para validação: Não registrado neste fluxo')
        self.assertNotContains(r, 'Ainda não registrado')
        self.assertNotContains(r, 'Fim da execução:')
        self.assertNotContains(r, 'name="intencao"')
        self.assertEqual(antes, self.retrato())
        self.assertIsNone(models.ExecucaoMudanca.objects.get(mudanca=self.m).fim_execucao)

    def test_cancelamento_nao_inventa_execucao(self):
        self.agir('cancelar')
        antes = self.retrato()
        self.assertContains(self.detalhe(), 'Cancelada antes da execução.')
        self.assertEqual(antes, self.retrato())
        self.assertFalse(models.ExecucaoMudanca.objects.exists())

    def test_resumo_legado_sem_autor_de_aceite_nao_causa_500(self):
        self.iniciar()
        # Legado ainda em curso, sem finalizador nem datas posteriores.
        antes = self.retrato()
        self.assertEqual(self.detalhe().status_code, 200)
        self.assertIsNone(self.m.execucao.finalizado_por_id)
        self.assertEqual(antes, self.retrato())

    def test_comparacao_padrao_mesma_e_inversa_sem_escrita(self):
        a, b = self.duas_revisoes()
        self.client.force_login(self.criador)
        antes = self.retrato()
        url = reverse('comparar_revisoes_mudanca', args=[self.m.pk])
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context['revisao_a'].numero, 1)
        self.assertEqual(r.context['revisao_b'].numero, 2)
        self.assertEqual(r.context['comparacao']['alterados'], 1)
        self.assertContains(r, 'Objetivo da segunda revisão')
        self.assertIn('private', r.headers['Cache-Control'])
        self.assertIn('no-store', r.headers['Cache-Control'])
        inversa = self.client.get(url, {'revisao_a':2,'revisao_b':1})
        linha = next(l for l in inversa.context['comparacao']['linhas'] if l['campo']=='objetivo')
        self.assertEqual((linha['a'],linha['b']), ('Objetivo da segunda revisão','OBJETIVO-PRIVADO'))
        mesma = self.client.get(url, {'revisao_a':1,'revisao_b':1})
        self.assertEqual(mesma.context['comparacao']['alterados'], 0)
        self.assertContains(mesma, 'A mesma revisão foi selecionada')
        self.assertEqual(antes, self.retrato())

    def test_comparacao_zero_uma_revisao_e_metodo(self):
        self.assertContains(self.comparacao(), 'Ainda não há duas revisões')
        self.agir('submeter')
        self.assertContains(self.comparacao(), 'Ainda não há duas revisões')
        self.assertEqual(self.client.post(reverse('comparar_revisoes_mudanca',args=[self.m.pk])).status_code, 405)

    def test_comparacao_parametros_invalidos_e_revisao_inexistente(self):
        self.duas_revisoes()
        for parametros in ({'revisao_a':'x','revisao_b':2},{'revisao_a':0,'revisao_b':2},{'revisao_a':1}):
            with self.subTest(parametros=parametros):
                self.assertEqual(self.comparacao(**parametros).status_code, 400)
        self.assertEqual(self.comparacao(revisao_a=1,revisao_b=999999).status_code, 404)

    def test_comparacao_nao_resolve_revisao_de_outra_mudanca(self):
        a,b = self.duas_revisoes()
        outra = models.Mudanca.objects.create(titulo='Outra mudança',equipe=self.equipe,criado_por=self.criador)
        models.RevisaoMudanca.objects.create(mudanca=outra,numero=99,plano={'objetivo':'SIGILO-OUTRA-MUDANCA'},submetido_por=self.criador)
        r = self.comparacao(revisao_a=1,revisao_b=99)
        self.assertNotContains(r, 'SIGILO-OUTRA-MUDANCA', status_code=404)

    def test_comparacao_legados_escape_datas_equivalentes_e_nomes_historicos(self):
        a,b = self.duas_revisoes()
        plano = deepcopy(b.plano)
        plano.update(objetivo='<script>plano</script>\nLinha dois', equipe_nome='Equipe histórica', responsavel_nome='Executor histórico')
        a.plano = deepcopy(plano)
        b.plano = deepcopy(plano)
        a.plano['janela_inicio']=self.m.janela_inicio.astimezone(dt_timezone.utc).isoformat()
        a.plano.pop('impacto')
        a.plano['janela_fim']='data inválida'
        a.plano['chave_interna_desconhecida']='SEGREDO-INTERNO-NAO-EXIBIR'
        a.save(update_fields=['plano']);b.save(update_fields=['plano'])
        models.User.objects.filter(pk=self.executor.pk).update(first_name='Nome atual diferente')
        r = self.comparacao()
        linhas = {l['campo']:l for l in r.context['comparacao']['linhas']}
        self.assertEqual(linhas['janela_inicio']['situacao'],'igual')
        self.assertEqual(linhas['impacto']['situacao'],'indisponivel')
        self.assertEqual(linhas['janela_fim']['situacao'],'indisponivel')
        self.assertContains(r,'&lt;script&gt;plano&lt;/script&gt;')
        self.assertNotContains(r,'<script>plano</script>')
        self.assertContains(r,'Equipe histórica')
        self.assertContains(r,'Executor histórico')
        self.assertNotContains(r,'Nome atual diferente')
        self.assertNotContains(r,'SEGREDO-INTERNO-NAO-EXIBIR')
        self.assertNotContains(r,'chave_interna_desconhecida')
        self.assertEqual(self.detalhe(self.criador).status_code,200)

    def test_comparacao_json_invalido_e_campos_tipos_desconhecidos(self):
        a,b = self.duas_revisoes()
        for plano,refs in (([],[]),({'objetivo':{'x':'NAO-IMPRIMIR'},'risco':True}, {'problemas':'invalido','ativos':[None]})):
            with self.subTest(plano=plano):
                a.plano=plano;a.referencias=refs;a.save(update_fields=['plano','referencias'])
                r=self.comparacao()
                self.assertEqual(r.status_code,200)
                self.assertGreater(r.context['comparacao']['indisponiveis'],0)
                self.assertNotContains(r,'NAO-IMPRIMIR')
                self.assertEqual(self.detalhe(self.criador).status_code,200)

    def test_comparacao_vazio_nao_e_chave_ausente(self):
        a,b = self.duas_revisoes()
        a.plano['irreversibilidade']=None;b.plano['irreversibilidade']=''
        self.assertEqual(next(l for l in comparar_revisoes(a,b)['linhas'] if l['campo']=='irreversibilidade')['situacao'],'igual')
        del a.plano['irreversibilidade']
        self.assertEqual(next(l for l in comparar_revisoes(a,b)['linhas'] if l['campo']=='irreversibilidade')['situacao'],'indisponivel')

    def test_comparacao_redige_prb_sem_diferencas_de_ids_ocultos(self):
        self.vinculos()
        self.duas_revisoes()
        models.Problema.objects.filter(pk=self.prb.pk).update(equipe=self.destino)
        models.Ativo.objects.filter(pk=self.ativo.pk).update(equipe=self.destino)
        r=self.comparacao()
        self.assertNotContains(r,self.prb.titulo)
        self.assertNotContains(r,reverse('detalhe_problema',args=[self.prb.pk]))
        self.assertContains(r,'Referência indisponível')
        self.assertContains(r,self.ativo.patrimonio)
        self.assertNotContains(r,reverse('detalhe_ativo',args=[self.ativo.pk]))

    def test_comparacao_acesso_atual_outra_equipe_solicitante_transferencia(self):
        self.duas_revisoes()
        for usuario in (self.outro,self.cliente):
            self.assertEqual(self.comparacao(usuario).status_code,404)
        self.assertEqual(self.comparacao(self.membro).status_code,200)
        models.Mudanca.objects.filter(pk=self.m.pk).update(equipe=self.destino)
        self.assertEqual(self.comparacao(self.criador).status_code,404)
        self.assertEqual(self.comparacao(self.outro).status_code,200)

    def test_comparacao_alem_da_pagina_sem_n_mais_um(self):
        a,b=self.duas_revisoes()
        self.client.force_login(self.criador)
        url=reverse('comparar_revisoes_mudanca',args=[self.m.pk])
        with CaptureQueriesContext(connection) as poucas:
            self.client.get(url,{'revisao_a':1,'revisao_b':2})
        for numero in range(3,26):
            models.RevisaoMudanca.objects.create(mudanca=self.m,numero=numero,plano=b.plano,submetido_por=self.criador)
        antes=self.retrato()
        with CaptureQueriesContext(connection) as muitas:
            r=self.client.get(url,{'revisao_a':1,'revisao_b':25})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.context['revisao_b'].numero,25)
        self.assertEqual(len(poucas),len(muitas))
        self.assertFalse(any(q['sql'].lstrip().upper().startswith(('INSERT','UPDATE','DELETE')) for q in muitas))
        self.assertEqual(antes,self.retrato())
