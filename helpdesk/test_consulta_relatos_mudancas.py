"""Regressões de feedback, navegação e consultas da v1.24.0."""
import csv
import io
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection
from django.test import TestCase, Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from . import test_execucao_revisoes_mudancas as casos
from .models import Mudanca, DecisaoMudanca
from .mudancas import RELATOS, transicionar_mudanca, classificar_janela, ConflitoMudanca, criar_mudanca
from .revisao_mudancas import contexto_revisao


class RelatosConsultaTests(TestCase):
    setUp = casos.ExecucaoRevisoesTests.setUp
    cadastro = casos.ExecucaoRevisoesTests.cadastro
    dados = casos.ExecucaoRevisoesTests.dados
    agir = casos.ExecucaoRevisoesTests.agir
    aprovar = casos.ExecucaoRevisoesTests.aprovar
    iniciar = casos.ExecucaoRevisoesTests.iniciar
    retrato = casos.ExecucaoRevisoesTests.retrato
    post = casos.ExecucaoRevisoesTests.post
    duas_revisoes = casos.ExecucaoRevisoesTests.duas_revisoes
    comparacao = casos.ExecucaoRevisoesTests.comparacao
    detalhe = casos.ExecucaoRevisoesTests.detalhe
    def test_relato_sem_alteracao_informa_ausencia_de_gravacao(self):
        self.iniciar()
        antes = self.retrato()
        atualizado = self.m.atualizado_em
        resposta = self.post('relato')
        # Usar o cliente para seguir somente depois de conferir o POST.
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(resposta.url.endswith('#conteudo-principal'))
        destino = self.client.get(resposta.url)
        self.assertContains(destino, 'Nenhuma alteração necessária nos relatos.')
        self.assertNotContains(destino, 'Registro incluído no histórico da mudança.')
        self.m.refresh_from_db()
        self.assertEqual(self.m.atualizado_em, atualizado)
        self.assertEqual(self.retrato(), antes)

    def sequencia_eventos(self):
        with connection.cursor() as cursor:
            if connection.vendor == 'postgresql':
                cursor.execute('SELECT last_value, is_called FROM helpdesk_eventomudanca_id_seq')
            else:
                cursor.execute("SELECT seq FROM sqlite_sequence WHERE name='helpdesk_eventomudanca'")
            return cursor.fetchone()

    def test_retorno_explicito_real_identico_vazio_e_contrato_antigo(self):
        self.iniciar()
        m, mudou = transicionar_mudanca(self.m.pk, self.executor,
            self.dados(acao='relato', motivo='Relato fictício', relato_execucao=' Trabalho '), com_resultado=True)
        self.assertTrue(mudou)
        self.assertIsInstance(m, Mudanca)
        versao = m.versao
        for extra in ({}, {'relato_execucao': ''}, {'relato_execucao': ' Trabalho '}, {'relato_execucao': 'Trabalho'}):
            antes, seq = self.retrato(), self.sequencia_eventos()
            m, mudou = transicionar_mudanca(m.pk, self.executor,
                self.dados(acao='relato', motivo='Sem alteração', **extra), com_resultado=True)
            self.assertFalse(mudou)
            self.assertEqual(m.versao, versao)
            self.assertEqual(self.retrato(), antes)
            self.assertEqual(self.sequencia_eventos(), seq)
        self.assertIsInstance(transicionar_mudanca(m.pk, self.executor,
            self.dados(acao='relato', motivo='Chamador anterior')), Mudanca)

    def test_relato_alterado_mensagem_e_reenvio_antigo(self):
        self.iniciar()
        dados = self.dados(acao='relato', motivo='Relato real', relato_execucao='Evidência fictícia')
        versao = self.m.versao
        self.client.force_login(self.executor)
        url = reverse('acao_mudanca', args=[self.m.pk])
        resposta = self.client.post(url, dados)
        self.assertContains(self.client.get(resposta.url), 'Registro incluído no histórico da mudança.')
        self.m.refresh_from_db()
        self.assertEqual((self.m.versao, self.m.estado), (versao+1, 'execucao'))
        self.assertEqual(self.m.eventos.filter(acao='relato').count(), 1)
        antes = self.retrato()
        self.assertEqual(self.client.post(url, dados).status_code, 409)
        self.assertEqual(self.retrato(), antes)

    def test_ausencia_de_alteracao_nao_contorna_motivo_versao_permissao_ou_texto(self):
        self.iniciar()
        casos_invalidos = [({'motivo': ''}, self.executor, ValidationError),
            ({'versao_atual': self.m.versao-1}, self.executor, ConflitoMudanca),
            ({}, self.outro, PermissionDenied),
            ({'relato_execucao': '   '}, self.executor, ValidationError),
            ({'impacto_residual': 'x'*4001}, self.executor, ValidationError)]
        for extra, ator, erro in casos_invalidos:
            antes = self.retrato()
            dados = {**self.dados(acao='relato', motivo='Motivo válido'), **extra}
            with self.subTest(extra=extra.keys()), self.assertRaises(erro):
                transicionar_mudanca(self.m.pk, ator, dados, com_resultado=True)
            self.assertEqual(self.retrato(), antes)

    def test_csrf_e_intencao_continuam_exigidos_no_relato_sem_alteracao(self):
        self.iniciar()
        antes = self.retrato()
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.executor)
        self.assertEqual(cliente.post(reverse('acao_mudanca', args=[self.m.pk]), self.dados(
            acao='relato', motivo='Sem token')).status_code, 403)
        self.assertEqual(self.post('relato', intencao=None).status_code, 400)
        self.assertEqual(self.retrato(), antes)

    def test_preparar_relato_expoe_opcionais_sem_torna_los_requisitos(self):
        self.iniciar()
        antes = self.retrato()
        resposta = self.post('relato', intencao='preparar_acao', motivo='', relato_execucao=' Texto bruto ')
        self.assertEqual(resposta.status_code, 200)
        form = resposta.context['acao_form']
        self.assertEqual(form.requisitos, ['motivo'])
        self.assertTrue(set(RELATOS) <= {f.name for f in form.campos_principais})
        self.assertFalse(set(RELATOS) & {f.name for f in form.campos_complementares})
        self.assertTrue(all(not form.fields[c].required for c in RELATOS))
        self.assertEqual(form['relato_execucao'].value(), ' Texto bruto ')
        self.assertContains(resposta, 'Opcional nesta ação.', count=5)
        self.assertContains(resposta, 'data-retomar-acao', count=1)
        self.assertEqual(self.retrato(), antes)

    def test_get_normal_nao_carrega_retomada_e_preparacao_mantem_ancora(self):
        self.iniciar()
        get = self.detalhe()
        self.assertNotContains(get, 'mudancas-acao.js')
        self.assertNotContains(get, 'data-retomar-acao')
        r = self.post('validar', intencao='preparar_acao', motivo='')
        self.assertContains(r, '#retorno-acao-mud')
        self.assertContains(r, 'id="retorno-acao-mud"', count=1)
        self.assertContains(r, 'mudancas-acao.js')

    def test_resumo_erros_aponta_campos_e_abre_complementares(self):
        self.iniciar()
        antes = self.retrato()
        r = self.post('validar', motivo='', impacto_residual='x'*4001)
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, 'id="retorno-acao-mud"', status_code=400, count=1)
        self.assertContains(r, 'href="#id_mud_transicao_motivo"', status_code=400)
        self.assertContains(r, 'href="#id_mud_transicao_impacto_residual"', status_code=400)
        self.assertContains(r, '<details class="mb-3" open>', status_code=400)
        self.assertEqual(self.retrato(), antes)

    def test_conflito_e_erro_de_versao_preservam_valores_e_resumo(self):
        self.iniciar()
        r = self.post('relato', versao_atual=self.m.versao-1, relato_execucao=' Não perder ')
        self.assertEqual(r.status_code, 409)
        self.assertContains(r, 'Seu preenchimento foi preservado', status_code=409)
        self.assertEqual(r.context['acao_form']['relato_execucao'].value(), ' Não perder ')
        r = self.post('relato', versao_atual='inválida', intencao='preparar_acao')
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, 'Revise a ação antes de continuar', status_code=400)
        self.assertNotContains(r, 'href="#id_mud_transicao_versao_atual"', status_code=400)

    def test_erro_em_nota_nao_ativa_retomada_do_formulario_principal(self):
        self.client.force_login(self.criador)
        r = self.client.post(reverse('nota_mudanca', args=[self.m.pk]), self.dados(texto=''))
        self.assertEqual(r.status_code, 400)
        self.assertNotContains(r, 'data-retomar-acao', status_code=400)
        self.assertNotContains(r, 'mudancas-acao.js', status_code=400)

    def test_contextos_distinguem_revisao_invalidada_e_decisao_preservada(self):
        revisoes = self.duas_revisoes()
        DecisaoMudanca.objects.filter(revisao=revisoes[0]).update(parecer='<b>Parecer fictício</b>', ciencia_irreversibilidade=True)
        self.coord.first_name = '<script>Nome atual</script>'
        self.coord.is_active = False
        self.coord.save(update_fields=['first_name','is_active'])
        antes = self.retrato()
        r = self.comparacao(revisao_a=1, revisao_b=2)
        self.assertEqual(r.context['contexto_a']['situacao'], 'Invalidada')
        self.assertEqual(r.context['contexto_a']['decisao']['resultado'], 'Aprovada')
        self.assertContains(r, '&lt;b&gt;Parecer fictício&lt;/b&gt;')
        self.assertContains(r, '&lt;script&gt;Nome atual&lt;/script&gt;')
        self.assertContains(r, 'não são nomes congelados')
        self.assertContains(r, 'Registrada')
        self.assertEqual(self.retrato(), antes)

    def test_contexto_sem_decisao_e_dados_legados_nao_sao_inventados(self):
        self.aprovar()
        self.agir('replanejar')
        self.agir('submeter')
        self.agir('replanejar')
        r = self.comparacao(revisao_a=1, revisao_b=2)
        self.assertIsNone(r.context['contexto_b']['decisao'])
        self.assertEqual(r.context['contexto_b']['situacao'], 'Retirada')
        self.assertContains(r, 'Não há decisão registrada nesta revisão.')
        legado = SimpleNamespace(numero=1, situacao=None, submetido_em=datetime(2020,1,1),
            decisao=SimpleNamespace(resultado=None, parecer=None, ciencia_irreversibilidade=None))
        c = contexto_revisao(legado)
        self.assertIn('não disponível', c['submetido_em'])
        self.assertIn('não disponível', c['submetido_por'])
        self.assertIn('não disponível', c['decisao']['parecer'])
        self.assertEqual(c['decisao']['ciencia'], 'Não disponível neste registro.')

    def test_contexto_mesma_inversa_e_plural_continuam_coerentes(self):
        self.duas_revisoes()
        r = self.comparacao(revisao_a=1, revisao_b=2)
        self.assertContains(r, '1 campo alterado')
        self.assertNotContains(r, '1 campos alterados')
        a, b = r.context['contexto_a'], r.context['contexto_b']
        r = self.comparacao(revisao_a=2, revisao_b=1)
        self.assertEqual((r.context['contexto_a'],r.context['contexto_b']), (b,a))
        r = self.comparacao(revisao_a=1, revisao_b=1)
        self.assertContains(r, '0 campos alterados')
        self.assertEqual(r.context['contexto_a'],r.context['contexto_b'])

    def test_classificacao_temporal_fronteiras_e_legados_sem_consulta(self):
        inicio, fim = self.m.janela_inicio, self.m.janela_fim
        with self.assertNumQueries(0):
            for instante, esperado in ((inicio-timedelta(microseconds=1),'futura'),(inicio,'aberta'),
                    (fim-timedelta(microseconds=1),'aberta'),(fim,'encerrada'),(fim+timedelta(seconds=1),'encerrada')):
                self.assertEqual(classificar_janela(self.m, instante), esperado)
            for i, f in ((None,None),(inicio,None),(fim,inicio),('inválida',fim),(inicio.replace(tzinfo=None),fim)):
                self.assertEqual(classificar_janela(SimpleNamespace(janela_inicio=i,janela_fim=f),inicio),'indisponivel')

    def test_fila_mostra_so_temporal_e_link_apesar_de_autorizacao_perdida(self):
        self.aprovar()
        self.coord.is_active=False
        self.coord.save(update_fields=['is_active'])
        self.client.force_login(self.criador)
        antes=self.retrato()
        with patch('helpdesk.views_mudancas.timezone.now',return_value=self.m.janela_inicio):
            r=self.client.get(reverse('listar_mudancas'))
        self.assertContains(r,'data-janela="aberta"')
        self.assertContains(r,f'/mudancas/{self.m.pk}/#inicio-mud')
        self.assertContains(r,'Janela aberta não significa autorização ou prontidão completa.')
        self.assertNotContains(r,'Pronta para executar')
        self.assertEqual(self.retrato(),antes)

    def test_fila_paginas_csv_e_consultas_nao_crescem_por_linha(self):
        self.aprovar()
        self.client.force_login(self.admin)
        url=reverse('listar_mudancas')
        with CaptureQueriesContext(connection) as uma:
            self.client.get(url)
        for n in range(20):
            m=criar_mudanca(self.criador,{**self.cadastro(),'titulo':f'Fila fictícia {n:02}'})
            for acao,ator in (('submeter',self.criador),('aprovar',self.coord)):
                m=transicionar_mudanca(m.pk,ator,dict(acao=acao,motivo='Página fictícia',versao_atual=m.versao))
        antes=self.retrato()
        with CaptureQueriesContext(connection) as vinte, patch('helpdesk.views_mudancas.classificar_janela',wraps=classificar_janela) as avaliar:
            r=self.client.get(url)
        self.assertEqual(len(uma),len(vinte))
        self.assertEqual(len(r.context['page_obj']),20)
        self.assertEqual(avaliar.call_count,20)
        self.assertTrue(all(c.args[1]==r.context['janela_avaliada_em'] for c in avaliar.call_args_list))
        self.assertEqual(self.client.get(url,{'page':2}).context['page_obj'].paginator.count,21)
        r=self.client.get(reverse('exportar_mudancas'))
        self.assertTrue(r.content.startswith(b'\xef\xbb\xbf'))
        linhas=list(csv.reader(io.StringIO(r.content.decode('utf-8-sig')),delimiter=';'))
        self.assertEqual((len(linhas),len(linhas[0])),(22,10))
        self.assertEqual(linhas[0][-1],'Autorização vigente')
        self.assertEqual(self.retrato(),antes)

    def test_fila_nao_classifica_rascunho_e_sigilo_dos_contextos_continua(self):
        self.client.force_login(self.criador)
        with patch('helpdesk.views_mudancas.classificar_janela') as avaliar:
            r=self.client.get(reverse('listar_mudancas'))
        avaliar.assert_not_called()
        self.assertNotContains(r,'data-janela=')
        self.duas_revisoes()
        for u in (self.outro,self.cliente):
            self.assertEqual(self.comparacao(u).status_code,404)
        self.criador.is_active=False
        self.criador.save(update_fields=['is_active'])
        self.assertEqual(self.comparacao(self.criador).status_code,302)
