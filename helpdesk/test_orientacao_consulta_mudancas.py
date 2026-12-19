"""Comportamentos de conflitos, diagnóstico, recorte e aceite da v1.25.0."""
import csv
import io
from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import PermissionDenied
from django.db import connection
from django.test import TestCase, Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from . import test_execucao_revisoes_mudancas as casos
from .models import Mudanca, RevisaoMudanca, DecisaoMudanca, User, IntegranteEquipe
from .mudancas import (PLANO, avaliar_inicio, avaliar_autorizacao, autorizacao_vigente,
    editar_mudanca, distribuir_mudanca, transicionar_mudanca, ConflitoMudanca)


class OrientacaoConsultaTests(TestCase):
    setUp = casos.ExecucaoRevisoesTests.setUp
    cadastro = casos.ExecucaoRevisoesTests.cadastro
    dados = casos.ExecucaoRevisoesTests.dados
    agir = casos.ExecucaoRevisoesTests.agir
    aprovar = casos.ExecucaoRevisoesTests.aprovar
    iniciar = casos.ExecucaoRevisoesTests.iniciar
    retrato = casos.ExecucaoRevisoesTests.retrato
    duas_revisoes = casos.ExecucaoRevisoesTests.duas_revisoes
    comparacao = casos.ExecucaoRevisoesTests.comparacao
    detalhe = casos.ExecucaoRevisoesTests.detalhe
    post = casos.ExecucaoRevisoesTests.post
    vinculos = casos.ExecucaoRevisoesTests.vinculos

    def plano_post(self, **extras):
        valores = {c: getattr(self.m, c) for c in PLANO}
        for c in ('janela_inicio', 'janela_fim'):
            valores[c] = timezone.localtime(valores[c]).strftime('%Y-%m-%dT%H:%M') if valores[c] else ''
        return {**valores, 'versao_atual': self.m.versao, 'intencao': 'salvar', **extras}

    def test_conflito_conserva_rascunho_e_consulta_instancia_salva_separada(self):
        rascunho = self.plano_post(titulo='RASCUNHO-ENVIADO', objetivo='<b>Texto recebido</b>', janela_inicio='data-invalida')
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(titulo='VERSAO-SALVA'))
        antes = self.retrato()
        self.client.force_login(self.criador)
        r = self.client.post(reverse('editar_mudanca', args=[self.m.pk]), rascunho)
        self.assertContains(r, 'Versão atual salva', status_code=409)
        self.assertEqual(r.context['plano_salvo']['mudanca'].titulo, 'VERSAO-SALVA')
        self.assertEqual(r.context['form']['titulo'].value(), 'RASCUNHO-ENVIADO')
        self.assertEqual(r.context['form']['janela_inicio'].value(), 'data-invalida')
        self.assertEqual(int(r.context['form']['versao_atual'].value()), rascunho['versao_atual'])
        self.assertEqual(self.retrato(), antes)

    def test_erros_resumo_datas_brutas_versao_e_csrf(self):
        self.client.force_login(self.criador)
        url = reverse('editar_mudanca', args=[self.m.pk])
        normal = self.client.get(url)
        self.assertNotContains(normal, 'data-retomar-planejamento')
        antes = self.retrato()
        dados = self.plano_post(titulo='', versao_atual='versao-invalida', janela_inicio='data-invalida',
            objetivo='<script>rascunho()</script>')
        r = self.client.post(url, dados)
        self.assertContains(r, 'data-retomar-planejamento', status_code=400)
        self.assertContains(r, 'href="#erro-planejamento-versao_atual"', status_code=400)
        self.assertContains(r, 'id="erro-planejamento-versao_atual"', status_code=400)
        self.assertContains(r, 'href="#id_janela_inicio"', status_code=400)
        self.assertContains(r, 'action="'+url+'#erros-planejamento-mud"', status_code=400)
        self.assertEqual(r.context['form']['versao_atual'].value(), 'versao-invalida')
        self.assertEqual(r.context['form']['janela_inicio'].value(), 'data-invalida')
        self.assertNotContains(r, '<script>rascunho()</script>', status_code=400)
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.criador)
        self.assertEqual(csrf.post(url, dados).status_code, 403)
        self.assertEqual(self.retrato(), antes)

    def test_preparacao_e_intencao_preservam_dados_sem_salvar(self):
        self.client.force_login(self.criador)
        url = reverse('criar_mudanca')
        dados = self.plano_post(versao_atual=0, equipe=self.equipe.pk, responsavel=self.executor.pk,
            intencao='carregar_executores', janela_inicio='invalida', objetivo='  Rascunho\nbruto  ')
        antes = self.retrato()
        with patch('helpdesk.views_mudancas.criar_mudanca') as gravar:
            r = self.client.post(url, dados)
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.context['form']['objetivo'].value(), dados['objetivo'])
            self.assertEqual(r.context['form']['janela_inicio'].value(), 'invalida')
            dados['intencao'] = 'forjada'
            self.assertContains(self.client.post(url, dados), 'Escolha Carregar executores ou Salvar', status_code=400)
            gravar.assert_not_called()
        self.assertEqual(self.retrato(), antes)

    def test_edicao_valida_conserva_campos_preenchidos_apos_corrigir_pendencias(self):
        self.m,_=editar_mudanca(self.m.pk,self.criador,self.dados(objetivo='',impacto=''))
        self.client.force_login(self.criador)
        dados=self.plano_post(objetivo='Objetivo corrigido',impacto='Impacto corrigido')
        r=self.client.post(reverse('editar_mudanca',args=[self.m.pk]),dados)
        self.assertEqual(r.status_code,302)
        self.m.refresh_from_db()
        self.assertEqual((self.m.objetivo,self.m.impacto),('Objetivo corrigido','Impacto corrigido'))

    def test_conflito_apos_validacao_consulta_valores_realmente_persistidos(self):
        self.client.force_login(self.criador)
        dados = self.plano_post(titulo='Texto perdedor')
        antes = self.m.eventos.count()

        def disputar(pk, ator, recebido):
            editar_mudanca(pk, self.criador, dict(versao_atual=dados['versao_atual'], titulo='<b>Salvo concorrente</b>'))
            raise ConflitoMudanca

        with patch('helpdesk.views_mudancas.editar_mudanca', side_effect=disputar):
            r = self.client.post(reverse('editar_mudanca', args=[self.m.pk]), dados)
        self.assertContains(r, '&lt;b&gt;Salvo concorrente&lt;/b&gt;', status_code=409)
        self.assertEqual(r.context['plano_salvo']['mudanca'].titulo, '<b>Salvo concorrente</b>')
        self.assertEqual(r.context['form']['titulo'].value(), 'Texto perdedor')
        self.assertEqual(self.m.eventos.count(), antes+1)

    def test_situacao_alterada_mantem_rascunho_e_apenas_consulta(self):
        self.client.force_login(self.criador)
        dados = self.plano_post(titulo='Rascunho anterior à submissão')
        self.agir('submeter')
        antes = self.retrato()
        url = reverse('editar_mudanca', args=[self.m.pk])
        r = self.client.post(url, dados)
        self.assertContains(r, 'não permite editar o planejamento', status_code=409)
        self.assertNotContains(r, 'Abrir formulário novo para reaplicar', status_code=409)
        self.assertNotContains(r, 'value="salvar"', status_code=409)
        self.assertEqual(r.context['form']['titulo'].value(), dados['titulo'])
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.retrato(), antes)

    def test_acesso_perdido_nao_apresenta_versao_salva(self):
        self.client.force_login(self.criador)
        dados = self.plano_post(titulo='Rascunho privado')
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(objetivo='SALVO-RESTRITO'))
        IntegranteEquipe.objects.filter(equipe=self.equipe, usuario=self.criador).delete()
        antes = self.retrato()
        r = self.client.post(reverse('editar_mudanca', args=[self.m.pk]), dados)
        self.assertEqual(r.status_code, 404)
        self.assertNotContains(r, 'SALVO-RESTRITO', status_code=404)
        self.assertNotContains(r, 'Versão atual salva', status_code=404)
        self.assertEqual(self.retrato(), antes)

    def test_reaplicacao_manual_nao_aceita_nova_disputa(self):
        self.client.force_login(self.criador)
        url = reverse('editar_mudanca', args=[self.m.pk])
        velho = self.plano_post(titulo='Rascunho')
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(objetivo='Primeira disputa'))
        self.assertEqual(self.client.post(url, velho).status_code, 409)
        novo_get = self.client.get(url)
        self.assertEqual(novo_get.context['form']['versao_atual'].value(), self.m.versao)
        reaplicado = self.plano_post(titulo='Rascunho reaplicado manualmente')
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(escopo='Segunda disputa'))
        antes = self.retrato()
        r = self.client.post(url, reaplicado)
        self.assertEqual(r.status_code, 409)
        self.assertEqual(int(r.context['form']['versao_atual'].value()), reaplicado['versao_atual'])
        self.assertEqual(self.retrato(), antes)

    def test_expiracao_isolada_nao_manda_corrigir_aprovador(self):
        self.aprovar()
        antes = self.retrato()
        avaliacao = avaliar_inicio(self.m, agora=self.m.janela_fim)
        item = next(i for i in avaliacao['itens'] if i['codigo'] == 'autorizacao')
        self.assertIn('A janela aprovada terminou', item['mensagem'])
        self.assertNotIn('aprovador', item['mensagem'].lower())
        self.assertEqual(self.retrato(), antes)

    def test_autorizacao_paridade_fronteiras_e_instante_unico(self):
        self.aprovar()
        antes = self.retrato()
        for instante, vigente, janela in (
                (self.m.janela_inicio-timedelta(microseconds=1), True, 'futura'),
                (self.m.janela_inicio, True, 'aberta'),
                (self.m.janela_fim-timedelta(microseconds=1), True, 'aberta'),
                (self.m.janela_fim, False, 'encerrada')):
            with self.subTest(janela=janela):
                a = avaliar_inicio(self.m, agora=instante)
                self.assertIs(autorizacao_vigente(self.m, instante), vigente)
                self.assertIs(a['autorizacao']['vigente'], vigente)
                self.assertEqual(a['janela'], janela)
                self.assertEqual({i['codigo'] for i in a['itens']},
                    {'estado','autorizacao','janela','equipe','executor','referencias'})
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio) as relogio:
            self.assertTrue(avaliar_inicio(self.m)['pronto'])
            self.assertEqual(relogio.call_count, 1)
        self.assertEqual(self.retrato(), antes)

    def test_causas_combinadas_equipe_aprovador_e_tempo_sem_inferir_exclusividade(self):
        self.aprovar()
        User.objects.filter(pk=self.coord.pk).update(is_active=False)
        self.equipe.ativa = False
        self.equipe.save(update_fields=['ativa'])
        self.m.refresh_from_db()
        antes = self.retrato()
        a = avaliar_autorizacao(self.m, self.m.janela_fim)
        self.assertFalse(a['vigente'])
        self.assertEqual({c['codigo'] for c in a['causas']},
            {'aprovador_elegivel','equipe_inativa','janela_encerrada'})
        self.assertEqual(self.retrato(), antes)

    def test_plano_metadados_revisao_e_decisao_sao_diagnosticados(self):
        self.aprovar()
        agora = self.m.janela_inicio
        r = self.m.revisao_atual
        original = dict(r.plano)
        for plano, codigo in (({**original, 'objetivo':'Outro valor'}, 'plano_divergente'), ({}, 'metadados')):
            RevisaoMudanca.objects.filter(pk=r.pk).update(plano=plano)
            self.m.refresh_from_db()
            a = avaliar_autorizacao(self.m, agora)
            self.assertFalse(a['vigente'])
            self.assertIn(codigo, {c['codigo'] for c in a['causas']})
        RevisaoMudanca.objects.filter(pk=r.pk).update(plano=original, situacao='retirada')
        self.m.refresh_from_db()
        self.assertIn('revisao_situacao', {c['codigo'] for c in avaliar_autorizacao(self.m, agora)['causas']})
        DecisaoMudanca.objects.filter(revisao_id=r.pk).delete()
        self.m.refresh_from_db()
        antes = self.retrato()
        self.assertIn('decisao_indisponivel', {c['codigo'] for c in avaliar_autorizacao(self.m, agora)['causas']})
        self.assertEqual(self.retrato(), antes)

    def test_janela_invalida_nao_confirma_autorizacao_e_post_revalida_expiracao(self):
        self.aprovar()
        with patch.object(self.m, 'janela_fim', 'instante-invalido'):
            a = avaliar_autorizacao(self.m, self.m.janela_inicio)
            self.assertFalse(a['vigente'])
            self.assertIn('janela_indisponivel', {c['codigo'] for c in a['causas']})
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_inicio):
            self.assertContains(self.detalhe(), 'As condições da mudança permitem iniciar.')
        antes = self.retrato()
        with patch('helpdesk.mudancas.timezone.now', return_value=self.m.janela_fim):
            self.assertEqual(self.post('iniciar').status_code, 400)
        self.assertEqual(self.retrato(), antes)

    def test_fila_nao_executa_diagnostico_completo_e_csv_mantem_dez_colunas(self):
        self.aprovar()
        self.client.force_login(self.admin)
        with patch('helpdesk.views_mudancas.avaliar_inicio', side_effect=AssertionError('Diagnóstico por linha')):
            self.assertEqual(self.client.get(reverse('listar_mudancas')).status_code, 200)
            r = self.client.get(reverse('exportar_mudancas'))
        self.assertEqual(r.status_code, 200)
        linhas = list(csv.reader(io.StringIO(r.content.decode('utf-8-sig')), delimiter=';'))
        self.assertTrue(linhas)
        self.assertTrue(all(len(linha) == 10 for linha in linhas))

    def test_modo_de_comparacao_invalido_e_recusado(self):
        self.duas_revisoes()
        for modo in ('forjado',''):
            with self.subTest(modo=modo):
                self.assertEqual(self.comparacao(modo=modo).status_code, 400)

    def test_recorte_uma_diferenca_totais_contexto_e_inversao(self):
        self.duas_revisoes()
        antes = self.retrato()
        completo = self.comparacao(revisao_a=1, revisao_b=2)
        recorte = self.comparacao(revisao_a=1, revisao_b=2, modo='diferencas')
        self.assertEqual((completo.status_code, recorte.status_code), (200,200))
        self.assertEqual(completo.context['quantidade_exibida'], 14)
        self.assertEqual(recorte.context['quantidade_exibida'], 1)
        self.assertContains(recorte, '1 campo mostrado de 14')
        self.assertEqual(completo.context['comparacao'], recorte.context['comparacao'])
        self.assertContains(recorte, 'Situação registrada da revisão')
        inversa = self.comparacao(revisao_a=2, revisao_b=1, modo='diferencas')
        linha, invertida = recorte.context['linhas_comparacao'][0], inversa.context['linhas_comparacao'][0]
        self.assertEqual((linha['a'], linha['b']), (invertida['b'], invertida['a']))
        self.assertIn('revisao_a=1&revisao_b=2&modo=todos', recorte.context['url_comparacao_completa'])
        self.assertEqual(self.retrato(), antes)

    def test_mesma_revisao_recorte_vazio_e_indisponibilidade_explicita(self):
        revisoes = self.duas_revisoes()
        vazio = self.comparacao(revisao_a=1, revisao_b=1, modo='diferencas')
        self.assertContains(vazio, 'Nenhuma diferença ou campo indisponível neste recorte')
        self.assertEqual(vazio.context['quantidade_exibida'], 0)
        plano = dict(revisoes[1].plano)
        plano.pop('escopo')
        plano['impacto'] = '<script>plano()</script>'
        RevisaoMudanca.objects.filter(pk=revisoes[1].pk).update(plano=plano)
        antes = self.retrato()
        r = self.comparacao(revisao_a=1, revisao_b=2, modo='diferencas')
        self.assertEqual(r.context['comparacao']['indisponiveis'], 1)
        self.assertEqual(r.context['quantidade_exibida'], 3)
        self.assertContains(r, 'Comparação indisponível')
        self.assertNotContains(r, '<script>plano()</script>')
        self.assertEqual(self.retrato(), antes)

    def test_recorte_consultas_constantes_e_acesso_restrito(self):
        self.vinculos()
        self.duas_revisoes()
        self.client.force_login(self.criador)
        url = reverse('comparar_revisoes_mudanca', args=[self.m.pk])
        contagens = []
        for modo in ('todos','diferencas'):
            with CaptureQueriesContext(connection) as consultas:
                r = self.client.get(url, dict(revisao_a=1, revisao_b=1, modo=modo))
            self.assertEqual(r.status_code, 200)
            contagens.append(len(consultas))
        self.assertEqual(contagens[0], contagens[1])
        self.prb.equipe = self.destino
        self.prb.save(update_fields=['equipe'])
        for modo in ('todos','diferencas'):
            r = self.client.get(url, dict(revisao_a=1, revisao_b=2, modo=modo))
            self.assertNotContains(r, self.prb.titulo)
        for usuario, status in ((self.outro,404),(self.cliente,404)):
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(url, dict(modo='diferencas')).status_code, status)

    def test_executor_recebe_orientacao_de_aceite_independente(self):
        self.iniciar()
        antes = self.retrato()
        r = self.detalhe(self.executor)
        self.assertContains(r, 'Você participou desta execução e não pode dar aceite')
        self.assertNotContains(r, '<option value="concluir"')
        self.assertEqual(self.retrato(), antes)

    def test_papel_independente_requisitos_da_situacao_e_final_encerrado(self):
        self.iniciar()
        self.assertContains(self.detalhe(self.membro), 'Seu papel atual não permite dar aceite')
        self.assertContains(self.detalhe(self.coord), 'aguarde o envio para validação')
        self.agir('validar', self.executor, relato_execucao='Execução fictícia', validacao='Verificação fictícia')
        self.assertContains(self.detalhe(self.coord), 'para Aceitar e concluir nesta situação')
        r = self.post('concluir', usuario=self.coord, resultado_confirmado='on',
            validacao='Verificação fictícia confirmada')
        self.assertEqual(r.status_code, 302)
        self.m.refresh_from_db()
        antes = self.retrato()
        r = self.detalhe(self.coord)
        self.assertContains(r, 'Esta mudança está encerrada. Não há novo aceite a registrar.')
        self.assertNotContains(r, 'aguarde o envio para validação')
        self.assertEqual(self.retrato(), antes)

    def test_passagem_preserva_impedimento_do_executor_anterior_e_sucessor(self):
        self.iniciar()
        self.m, _ = distribuir_mudanca(self.m.pk, self.coord, self.dados(
            equipe=self.equipe, responsavel=self.membro, motivo='Passagem fictícia'))
        antes = self.retrato()
        for u in (self.executor,self.membro):
            r = self.detalhe(u)
            self.assertContains(r, 'Você participou desta execução e não pode dar aceite')
            self.assertNotContains(r, '<option value="falhou"')
            with self.assertRaises(PermissionDenied):
                transicionar_mudanca(self.m.pk,u,self.dados(acao='falhou',motivo='POST indevido'))
        self.assertEqual(self.retrato(), antes)

    def test_coordenador_e_administrador_que_iniciam_reversao_nao_dao_aceite(self):
        self.iniciar()
        self.agir('reverter', self.admin)
        antes = self.retrato()
        r = self.detalhe(self.admin)
        self.assertContains(r, 'Você participou desta execução e não pode dar aceite')
        self.assertContains(r, 'A restrição também vale para coordenadores e administradores participantes')
        self.assertContains(r, 'Responsabilidade')
        self.assertNotContains(r, '<option value="revertida"')
        self.assertContains(self.detalhe(self.coord), 'para Aceitar restauração e encerrar nesta situação')
        with self.assertRaises(PermissionDenied):
            transicionar_mudanca(self.m.pk,self.admin,self.dados(acao='revertida',motivo='Aceite indevido'))
        self.assertEqual(self.retrato(), antes)

    def test_legado_sem_execucao_informa_limite_sem_fabricar_participantes(self):
        Mudanca.objects.filter(pk=self.m.pk).update(estado='validacao')
        self.m.refresh_from_db()
        antes = self.retrato()
        self.assertContains(self.detalhe(self.coord), 'Os dados de execução e participação não estão disponíveis')
        self.assertEqual(self.retrato(), antes)
