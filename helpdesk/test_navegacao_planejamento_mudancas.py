"""Regressões de navegação e recuperação da v1.26.0, em massas próprias."""
import csv
import io
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

from django.db import connection
from django.test import TestCase, Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from . import test_orientacao_consulta_mudancas as casos
from .models import Mudanca, RevisaoMudanca, DecisaoMudanca, IntegranteEquipe
from .mudancas import (PLANO, editar_mudanca, transicionar_mudanca, criar_mudanca,
    filtrar_janela, classificar_janela, autorizacao_vigente)
from .views_mudancas import selecionar
from .planejamento_mudancas import comparar_rascunho


class NavegacaoPlanejamentoTests(TestCase):
    setUp = casos.OrientacaoConsultaTests.setUp
    cadastro = casos.OrientacaoConsultaTests.cadastro
    dados = casos.OrientacaoConsultaTests.dados
    agir = casos.OrientacaoConsultaTests.agir
    aprovar = casos.OrientacaoConsultaTests.aprovar
    iniciar = casos.OrientacaoConsultaTests.iniciar
    retrato = casos.OrientacaoConsultaTests.retrato
    plano_post = casos.OrientacaoConsultaTests.plano_post

    def test_transferencia_confirma_na_fila_quando_coordenador_perde_acesso(self):
        self.client.force_login(self.coord)
        r = self.client.post(reverse('distribuir_mudanca', args=[self.m.pk]), dict(
            equipe=self.destino.pk, responsavel=self.outro.pk, motivo='Transferência fictícia',
            versao_atual=self.m.versao, intencao='salvar'), follow=True)
        self.assertRedirects(r, reverse('listar_mudancas'))
        self.assertContains(r, 'Responsabilidade registrada.')
        self.assertNotContains(r, self.m.titulo)
        self.assertEqual(self.client.get(reverse('detalhe_mudanca', args=[self.m.pk])).status_code, 404)

    def test_reprovada_apresenta_parecer_atual_e_atalho_sem_transicao(self):
        self.agir('submeter')
        self.m = transicionar_mudanca(self.m.pk, self.coord,
            self.dados(acao='reprovar', motivo='<b>Rever plano fictício</b>'))
        antes = self.retrato()
        self.client.force_login(self.criador)
        r = self.client.get(reverse('detalhe_mudanca', args=[self.m.pk]), {'revisoes_page': 99})
        self.assertContains(r, 'id="retomada-mud"')
        self.assertContains(r, '&lt;b&gt;Rever plano fictício&lt;/b&gt;')
        self.assertContains(r, 'href="#id_mud_transicao_acao"')
        self.assertEqual(self.retrato(), antes)

    def test_filtro_janela_encerrada_exclui_futura_antes_de_contar(self):
        self.aprovar()
        self.client.force_login(self.admin)
        r = self.client.get(reverse('listar_mudancas'), {'janela': 'encerrada'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context['resumo']['total'], 0)
        self.assertContains(r, 'Condição da janela')

    def test_resumo_conflito_distingue_rascunho_e_salvo(self):
        rascunho = self.plano_post(titulo='Título local', objetivo='Objetivo local')
        self.m, _ = editar_mudanca(self.m.pk, self.criador, self.dados(titulo='Título salvo'))
        self.client.force_login(self.criador)
        r = self.client.post(reverse('editar_mudanca', args=[self.m.pk]), rascunho)
        self.assertContains(r, 'Comparar rascunho e versão salva', status_code=409)
        self.assertGreaterEqual(r.context['plano_salvo']['comparacao']['diferentes'], 2)
        self.assertEqual(int(r.context['form']['versao_atual'].value()), rascunho['versao_atual'])

    def distribuir_post(self, usuario=None, **extras):
        self.client.force_login(usuario or self.coord)
        dados = dict(
            equipe=self.destino.pk, responsavel=self.outro.pk, motivo='Transferência fictícia',
            versao_atual=self.m.versao, intencao='salvar')
        return self.client.post(reverse('distribuir_mudanca', args=[self.m.pk]), {**dados, **extras})

    def reprovar(self, parecer='Parecer fictício atual'):
        self.agir('submeter')
        self.m = transicionar_mudanca(self.m.pk, self.coord, self.dados(acao='reprovar', motivo=parecer))

    def test_transferencia_administrador_mantem_detalhe_e_evento_unico(self):
        eventos, versao = self.m.eventos.count(), self.m.versao
        r = self.distribuir_post(self.admin)
        self.assertRedirects(r, reverse('detalhe_mudanca', args=[self.m.pk]))
        self.m.refresh_from_db()
        self.assertEqual((self.m.eventos.count(), self.m.versao), (eventos+1, versao+1))
        antes = self.retrato()
        self.client.get(r.url)
        self.client.get(r.url)
        self.assertEqual(self.retrato(), antes)

    def test_transferencia_coordenador_tambem_no_destino_mantem_detalhe(self):
        IntegranteEquipe.objects.create(equipe=self.destino, usuario=self.coord)
        self.assertRedirects(self.distribuir_post(), reverse('detalhe_mudanca', args=[self.m.pk]))

    def test_transferencia_sem_alteracao_nao_cria_evento(self):
        self.client.force_login(self.coord)
        antes = self.retrato()
        r = self.client.post(reverse('distribuir_mudanca', args=[self.m.pk]), dict(
            equipe=self.equipe.pk, responsavel=self.executor.pk, motivo='Conferência sem alteração',
            versao_atual=self.m.versao, intencao='salvar'), follow=True)
        self.assertContains(r, 'Nenhuma alteração necessária.')
        self.assertEqual(self.retrato(), antes)

    def test_transferencia_conflito_erro_preparacao_e_destino_forjado(self):
        self.client.force_login(self.coord)
        url = reverse('distribuir_mudanca', args=[self.m.pk])
        for extras, status in (({'versao_atual':0},400), ({'motivo':''},400),
                ({'intencao':'carregar_executores'},200), ({'intencao':'forjada'},400)):
            dados = dict(equipe=self.destino.pk, responsavel=self.outro.pk, motivo=' Motivo recebido ',
                versao_atual=self.m.versao, intencao='salvar', next='https://example.invalid/')
            dados.update(extras)
            antes = self.retrato()
            r = self.client.post(url,dados)
            self.assertEqual(r.status_code,status)
            self.assertNotContains(r,'Responsabilidade registrada.',status_code=status)
            self.assertEqual(r.context['form']['motivo'].value(),dados['motivo'])
            self.assertEqual(self.retrato(),antes)
        antigo=self.m.versao
        self.m,_=editar_mudanca(self.m.pk,self.criador,self.dados(impacto='Disputa fictícia'))
        r=self.client.post(url,dict(equipe=self.destino.pk,responsavel=self.outro.pk,motivo='Versão anterior',
            versao_atual=antigo,intencao='salvar'))
        self.assertEqual(r.status_code,409)
        self.assertEqual(int(r.context['form']['versao_atual'].value()),antigo)
        self.assertEqual(self.distribuir_post().url,reverse('listar_mudancas'))

    def test_transferencia_post_direto_sem_permissao_e_destinatario_restrito(self):
        antes=self.retrato()
        self.assertEqual(self.distribuir_post(self.membro).status_code,403)
        self.assertEqual(self.retrato(),antes)
        self.assertEqual(self.distribuir_post().status_code,302)
        self.client.force_login(self.outro)
        r=self.client.get(reverse('detalhe_mudanca',args=[self.m.pk]))
        self.assertEqual(r.status_code,200)
        self.assertNotContains(r,self.prb.titulo)

    def test_retomada_parecer_fora_da_pagina_e_apenas_revisao_atual(self):
        contagens=[]
        self.client.force_login(self.criador)
        for i in range(22):
            if i:
                self.agir('replanejar')
            self.reprovar(f'Parecer exclusivo da revisão {i+1}')
            if i in (0,21):
                with CaptureQueriesContext(connection) as consultas:
                    self.client.get(reverse('detalhe_mudanca',args=[self.m.pk]))
                contagens.append(len(consultas))
        self.assertGreater(contagens[0],0)
        self.assertEqual(contagens[0],contagens[1])
        print(f'MEDICAO v126 parecer: 1 e 22 revisões, {contagens[0]} consultas em cada detalhe.')
        antes=self.retrato()
        r=self.client.get(reverse('detalhe_mudanca',args=[self.m.pk]),{'revisoes_page':2})
        self.assertNotIn(self.m.revisao_atual_id,[x.pk for x in r.context['revisoes_mud']])
        self.assertEqual(r.context['retomada_mud']['numero'],22)
        self.assertEqual(r.context['retomada_mud']['decisao']['parecer'],'Parecer exclusivo da revisão 22')
        self.assertEqual(self.retrato(),antes)

    def test_retomada_leitor_nao_recebe_atalho_e_demais_situacoes_nao_recebem_bloco(self):
        self.reprovar()
        self.client.force_login(self.membro)
        r=self.client.get(reverse('detalhe_mudanca',args=[self.m.pk]))
        self.assertContains(r,'Sua permissão atual permite consultar o parecer')
        self.assertNotContains(r,'href="#id_mud_transicao_acao"')
        self.agir('replanejar')
        r=self.client.get(reverse('detalhe_mudanca',args=[self.m.pk]))
        self.assertNotContains(r,'id="retomada-mud"')

    def test_retomada_sem_decisao_ou_revisao_nao_inventa_parecer(self):
        self.reprovar()
        DecisaoMudanca.objects.filter(revisao_id=self.m.revisao_atual_id).delete()
        self.client.force_login(self.criador)
        url=reverse('detalhe_mudanca',args=[self.m.pk])
        self.assertContains(self.client.get(url),'A decisão de reprovação ou seu parecer não está disponível')
        Mudanca.objects.filter(pk=self.m.pk).update(revisao_atual=None)
        self.assertContains(self.client.get(url),'A revisão atual não está disponível')

    def test_retomada_referencia_legada_a_revisao_alheia_nao_expoe_parecer(self):
        self.reprovar()
        privado=criar_mudanca(self.outro,{**self.cadastro(),'equipe':self.destino,'responsavel':self.outro})
        revisao=RevisaoMudanca.objects.create(mudanca=privado,numero=1,plano={},autores=[],referencias={},submetido_por=self.outro,situacao='reprovada')
        DecisaoMudanca.objects.create(revisao=revisao,autor=self.outro,resultado='reprovada',parecer='PARECER-OUTRA-EQUIPE')
        Mudanca.objects.filter(pk=self.m.pk).update(revisao_atual=revisao)
        self.client.force_login(self.criador)
        r=self.client.get(reverse('detalhe_mudanca',args=[self.m.pk]))
        self.assertNotContains(r,'PARECER-OUTRA-EQUIPE')
        self.assertContains(r,'A revisão atual não está disponível')

    def test_retomada_preserva_preparacao_exige_motivo_e_revalida_versao(self):
        self.reprovar()
        self.client.force_login(self.criador)
        url=reverse('acao_mudanca',args=[self.m.pk])
        dados=dict(versao_atual=self.m.versao,acao='replanejar',motivo='  Motivo recebido  ',intencao='preparar_acao')
        antes=self.retrato()
        r=self.client.post(url,dados)
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.context['acao_form']['motivo'].value(),dados['motivo'])
        self.assertEqual(self.retrato(),antes)
        r=self.client.post(url,{**dados,'intencao':'registrar_acao','motivo':''})
        self.assertEqual(r.status_code,400)
        revisao=self.m.revisao_atual_id
        self.agir('replanejar')
        antes=self.retrato()
        self.assertEqual(self.client.post(url,{**dados,'intencao':'registrar_acao'}).status_code,409)
        self.assertEqual(self.retrato(),antes)
        self.assertTrue(DecisaoMudanca.objects.filter(revisao_id=revisao,resultado='reprovada').exists())

    def test_filtro_paridade_fronteiras_e_legados_sem_escrita(self):
        self.aprovar()
        ini,fim=self.m.janela_inicio,self.m.janela_fim
        antes=self.retrato()
        for agora,codigo in ((ini-timedelta(microseconds=1),'futura'),(ini,'aberta'),
                (fim-timedelta(microseconds=1),'aberta'),(fim,'encerrada')):
            for condicao in ('futura','aberta','encerrada','indisponivel'):
                self.assertEqual(filtrar_janela(Mudanca.objects.all(),condicao,agora).exists(),condicao==codigo)
            self.assertEqual(classificar_janela(self.m,agora),codigo)
        for inicio,final in ((None,None),(None,fim),(ini,None),(fim,ini),(ini,ini),
                (ini.replace(tzinfo=None),fim),('inválido',fim)):
            self.assertEqual(classificar_janela(SimpleNamespace(janela_inicio=inicio,janela_fim=final),ini),'indisponivel')
        self.assertEqual(self.retrato(),antes)
        # Ambos nulos são representáveis sem enfraquecer a constraint do banco.
        Mudanca.objects.filter(pk=self.m.pk).update(janela_inicio=None,janela_fim=None)
        self.assertTrue(filtrar_janela(Mudanca.objects.all(),'indisponivel',ini).exists())

    def test_filtro_ausente_vazio_incompativel_invalido_e_ambiguo(self):
        self.client.force_login(self.admin)
        fila,csv_url=reverse('listar_mudancas'),reverse('exportar_mudancas')
        for parametro in ('','?janela='):
            self.assertEqual(self.client.get(fila+parametro).context['resumo']['total'],1)
        for parametro in ('?janela=aberta&estado=planejamento','?janela=indisponivel'):
            self.assertEqual(self.client.get(fila+parametro).context['resumo']['total'],0)
        for parametro in ('?janela=errada','?janela=futura&janela=aberta',
                '?inicio_de=2026-01-01&inicio_de=2026-02-01',
                '?inicio_ate=2026-01-01&inicio_ate=2026-02-01'):
            for url in (fila,csv_url):
                r=self.client.get(url+parametro)
                self.assertEqual(r.status_code,400)
                self.assertNotIn('Content-Disposition',r)
        self.assertEqual(self.client.get(fila+'?janela=futura&janela=futura').status_code,200)

    def test_filtro_paginacao_csv_todo_conjunto_e_quantidade_consultas(self):
        self.aprovar()
        self.client.force_login(self.admin)
        fila=reverse('listar_mudancas')
        with CaptureQueriesContext(connection) as pequenas:
            r=self.client.get(fila,{'janela':'futura'})
        pequenas=list(pequenas)
        for i in range(22):
            n=criar_mudanca(self.criador,{**self.cadastro(),'titulo':f'=Filtro {i:02}'})
            n=transicionar_mudanca(n.pk,self.criador,dict(versao_atual=n.versao,acao='submeter',motivo='Massa isolada'))
            transicionar_mudanca(n.pk,self.coord,dict(versao_atual=n.versao,acao='aprovar',motivo='Parecer independente'))
        antes=self.retrato()
        with CaptureQueriesContext(connection) as grandes:
            r=self.client.get(fila,{'janela':'futura'})
        grandes=list(grandes)
        self.assertEqual(r.context['resumo']['total'],23)
        self.assertEqual(len(r.context['page_obj']),20)
        self.assertContains(r,'janela=futura&amp;page=2')
        self.assertContains(r,'href="'+reverse('listar_mudancas')+'">Limpar')
        self.assertLessEqual(len(grandes),len(pequenas)+1)
        self.assertGreater(len(pequenas),0)
        self.assertFalse(any(q['sql'].lstrip().upper().startswith(('INSERT','UPDATE','DELETE')) for q in grandes))
        pagina2=self.client.get(fila,{'janela':'futura','page':2})
        self.assertEqual(len(pagina2.context['page_obj']),3)
        r=self.client.get(reverse('exportar_mudancas'),{'janela':'futura','page':2})
        self.assertTrue(r.content.startswith(b'\xef\xbb\xbf'))
        linhas=list(csv.reader(io.StringIO(r.content.decode('utf-8-sig')),delimiter=';'))
        self.assertEqual(len(linhas),24)
        self.assertTrue(all(len(l)==10 for l in linhas))
        self.assertTrue(all(l[1].startswith('\t=') for l in linhas[1:] if 'Filtro' in l[1]))
        contagens_csv=[]
        for params in ({},{'janela':'futura'}):
            with CaptureQueriesContext(connection) as consultas:
                self.client.get(reverse('exportar_mudancas'),params)
            contagens_csv.append(len(consultas))
        self.assertGreater(contagens_csv[0],0)
        self.assertEqual(contagens_csv[0],contagens_csv[1])
        self.assertEqual(self.retrato(),antes)
        print(f'MEDICAO v126 fila: 1 item={len(pequenas)} consultas; 20/23 itens={len(grandes)} consultas.')
        print(f'MEDICAO v126 CSV: {contagens_csv[0]} consultas sem filtro e {contagens_csv[1]} com filtro para os mesmos 23 resultados.')

    def test_filtro_respeita_acesso_combinacoes_e_csv_administrativo(self):
        self.aprovar()
        self.client.force_login(self.criador)
        params=dict(janela='futura',q=self.m.titulo,risco='medio',equipe=self.equipe.pk,responsavel=self.executor.pk)
        self.assertEqual(self.client.get(reverse('listar_mudancas'),params).context['resumo']['total'],1)
        self.assertEqual(self.client.get(reverse('exportar_mudancas'),params).status_code,403)
        self.client.force_login(self.outro)
        self.assertEqual(self.client.get(reverse('listar_mudancas'),{'janela':'futura'}).context['resumo']['total'],0)

    def test_instante_unico_na_selecao_rotulos_e_autorizacao_csv(self):
        self.aprovar()
        self.client.force_login(self.admin)
        instante=self.m.janela_inicio
        with patch('helpdesk.views_mudancas.timezone.now',return_value=instante), \
                patch('helpdesk.views_mudancas.selecionar',wraps=selecionar) as selecao, \
                patch('helpdesk.views_mudancas.classificar_janela',wraps=classificar_janela) as rotulo:
            r=self.client.get(reverse('listar_mudancas'),{'janela':'aberta'})
            self.assertEqual(selecao.call_args.args[2],instante)
            self.assertEqual(rotulo.call_args.args[1],instante)
            self.assertEqual(r.context['janela_avaliada_em'],instante)
        with patch('helpdesk.views_mudancas.timezone.now',return_value=instante), \
                patch('helpdesk.views_mudancas.autorizacao_vigente',return_value=False) as autorizacao:
            r=self.client.get(reverse('exportar_mudancas'),{'janela':'aberta'})
            self.assertEqual(autorizacao.call_args.args[1],instante)
            self.assertIn(';Não',r.content.decode('utf-8'))

    def test_csv_nao_muda_instante_ao_cruzar_fim_da_janela_entre_linhas(self):
        self.aprovar()
        n=criar_mudanca(self.criador,{**self.cadastro(),
            'janela_inicio':self.m.janela_inicio,'janela_fim':self.m.janela_fim})
        for acao,ator in (('submeter',self.criador),('aprovar',self.coord)):
            n=transicionar_mudanca(n.pk,ator,dict(acao=acao,versao_atual=n.versao,motivo='Fronteira isolada'))
        self.client.force_login(self.admin)
        instante=self.m.janela_fim-timedelta(microseconds=1)
        instantes=[]
        with patch('helpdesk.views_mudancas.timezone.now',return_value=instante) as relogio:
            def avaliar(m,agora):
                instantes.append(agora)
                relogio.return_value=self.m.janela_fim+timedelta(microseconds=1)
                return autorizacao_vigente(m,agora)
            with patch('helpdesk.views_mudancas.autorizacao_vigente',side_effect=avaliar):
                r=self.client.get(reverse('exportar_mudancas'),{'janela':'aberta'})
        linhas=list(csv.reader(io.StringIO(r.content.decode('utf-8-sig')),delimiter=';'))
        self.assertEqual(instantes,[instante,instante])
        self.assertEqual(len(linhas),3)
        self.assertTrue(all(l[-1]=='Sim' for l in linhas[1:]))

    def conflito(self, **extras):
        dados=self.plano_post(**extras)
        self.m,_=editar_mudanca(self.m.pk,self.criador,self.dados(titulo='Salvo concorrente'))
        self.client.force_login(self.criador)
        antes=self.retrato()
        r=self.client.post(reverse('editar_mudanca',args=[self.m.pk]),dados)
        self.assertEqual(r.status_code,409)
        self.assertEqual(self.retrato(),antes)
        return r

    def test_comparacao_texto_literal_espacos_unicode_escape_e_permitidos(self):
        r=self.conflito(objetivo='  Árvore\n<script>exemplo()</script>  ',irreversibilidade='',
            equipe='SEGREDO-FORJADO',csrfmiddlewaretoken='SEGREDO-FORJADO',intencao='salvar')
        linhas={l['campo']:l for l in r.context['plano_salvo']['comparacao']['linhas']}
        self.assertEqual(set(linhas),set(PLANO))
        self.assertEqual(linhas['objetivo']['enviado'],'  Árvore\n<script>exemplo()</script>  ')
        self.assertEqual(linhas['objetivo']['situacao'],'diferente')
        self.assertEqual(linhas['irreversibilidade']['situacao'],'igual')
        self.assertNotContains(r,'<script>exemplo()</script>',status_code=409)
        self.assertNotContains(r,'SEGREDO-FORJADO',status_code=409)
        for linha in linhas.values():
            self.assertContains(r,'id="'+linha['destino']+'"',status_code=409)

    def test_comparacao_invalidos_ausentes_e_longo_nao_fabricam_diferenca(self):
        r=self.conflito(objetivo='x'*10001,janela_inicio='data-inválida',risco='forjado')
        linhas={l['campo']:l for l in r.context['plano_salvo']['comparacao']['linhas']}
        for campo in ('objetivo','janela_inicio','risco'):
            self.assertEqual(linhas[campo]['situacao'],'indisponivel')
        self.assertEqual(r.context['form']['objetivo'].value(),'x'*10001)
        dados=self.plano_post(versao_atual=self.m.versao-1)
        dados.pop('escopo')
        r=self.client.post(reverse('editar_mudanca',args=[self.m.pk]),dados)
        linha=next(l for l in r.context['plano_salvo']['comparacao']['linhas'] if l['campo']=='escopo')
        self.assertEqual(linha['situacao'],'indisponivel')

    def test_comparacao_instantes_equivalentes_zero_diferencas_e_versao_antiga(self):
        antigo=self.m.versao
        self.m,_=editar_mudanca(self.m.pk,self.criador,self.dados(titulo='Outro título salvo'))
        dados=self.plano_post(versao_atual=antigo,janela_inicio=self.m.janela_inicio.isoformat(),janela_fim=self.m.janela_fim.isoformat())
        self.client.force_login(self.criador)
        r=self.client.post(reverse('editar_mudanca',args=[self.m.pk]),dados)
        comparacao=r.context['plano_salvo']['comparacao']
        self.assertEqual((comparacao['diferentes'],comparacao['indisponiveis']),(0,0))
        self.assertContains(r,'A versão enviada continua desatualizada',status_code=409)
        self.assertEqual(int(r.context['form']['versao_atual'].value()),antigo)

    def test_resumo_sem_gravacao_sem_atribuicao_nem_renovacao_com_estado_alterado(self):
        self.client.force_login(self.criador)
        dados=self.plano_post(objetivo='Rascunho permitido')
        self.agir('submeter')
        antes=self.retrato()
        with CaptureQueriesContext(connection) as consultas:
            r=self.client.post(reverse('editar_mudanca',args=[self.m.pk]),dados)
        self.assertContains(r,'Comparar rascunho e versão salva',status_code=409)
        self.assertNotContains(r,'value="salvar"',status_code=409)
        self.assertEqual(int(r.context['form']['versao_atual'].value()),dados['versao_atual'])
        self.assertEqual(self.retrato(),antes)
        self.assertFalse(any(q['sql'].lstrip().upper().startswith(('INSERT','UPDATE','DELETE')) for q in consultas))

    def test_comparacao_respeita_acesso_perdido_csrf_e_model_form_alterado(self):
        r=self.conflito(titulo='Título vindo do POST')
        linha=next(l for l in r.context['plano_salvo']['comparacao']['linhas'] if l['campo']=='titulo')
        self.assertEqual(linha['salvo'],'Salvo concorrente')
        self.assertEqual(r.context['form'].instance.titulo,'Título vindo do POST')
        with CaptureQueriesContext(connection) as resumo:
            comparar_rascunho(r.context['form'],r.context['plano_salvo']['mudanca'])
        self.assertEqual(len(resumo),0)
        print('MEDICAO v126 resumo: 12 campos comparados sem consultas adicionais.')
        csrf=Client(enforce_csrf_checks=True)
        csrf.force_login(self.criador)
        url=reverse('editar_mudanca',args=[self.m.pk])
        self.assertEqual(csrf.post(url,self.plano_post()).status_code,403)
        IntegranteEquipe.objects.filter(usuario=self.criador,equipe=self.equipe).delete()
        r=self.client.post(url,self.plano_post())
        self.assertEqual(r.status_code,404)
        self.assertNotContains(r,'Salvo concorrente',status_code=404)
