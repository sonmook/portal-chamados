"""Trinta cenários Chromium de mudanças em processo, massa e recuperação próprios."""
from contextlib import contextmanager
from datetime import datetime, timedelta
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
from urllib.request import urlopen
from wsgiref.simple_server import make_server
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main():
    # A API síncrona do Playwright mantém um loop interno nesta thread. O runner
    # não agenda corrotinas Django: suas verificações ORM são sequenciais e usam
    # somente o banco efêmero criado abaixo. Não se aplica ao processo do portal.
    os.environ['DJANGO_ALLOW_ASYNC_UNSAFE'] = 'true'
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--postgresql', action='store_true')
    args = parser.parse_args()
    saida = ROOT/'artifacts'/('homologacao-postgresql' if args.postgresql else 'homologacao-funcional')/'mudancas'
    saida.mkdir(parents=True, exist_ok=True)
    from scripts.banco_homologacao import ambiente_temporario
    from scripts.validar_fluxo_atendimento import Silencioso
    from playwright.sync_api import sync_playwright, expect
    resultados, capturas, erros_js = [], [], []
    rascunho_sem_executor = {'cadastro_e_detalhe': False, 'fila': False, 'atribuicao_posterior': False}
    preparacao_revisao = dict(checklist=False, preenchimento=False, independencia=False, historico=False)
    execucao_revisoes = dict(inicio=False, acoes=False, encerramento=False, comparacao=False)
    consulta_relatos = dict(relatos=False, retomada=False, contexto=False, janela=False)
    orientacao_consulta = dict(conflito=False, diagnostico=False, diferencas=False, aceite=False)
    navegacao_planejamento = dict(transferencia=False, retomada=False, janela=False, rascunho=False)
    concluido, dados = False, None
    commit = os.environ.get('NEXALTRI_VALIDACAO_COMMIT')
    if not commit:
        try:
            commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
        except (OSError, subprocess.CalledProcessError):
            commit = None
    if commit and not re.fullmatch('[0-9a-f]{40}', commit):
        commit = None

    @contextmanager
    def etapa(codigo, nome):
        print(f'RUN {codigo}: {nome}', flush=True)
        try:
            yield
        except Exception:
            resultados.append({'codigo': codigo, 'cenario': nome, 'resultado': 'falhou'})
            raise
        else:
            resultados.append({'codigo': codigo, 'cenario': nome, 'resultado': 'aprovado'})
            print(f'PASS {codigo}: {nome}', flush=True)

    def capturar(page, nome, *, inteira=True):
        conteudo = page.screenshot(path=str(saida/(nome+'.png')), full_page=inteira, animations='disabled')
        capturas.append({'arquivo': nome+'.png', 'sha256': hashlib.sha256(conteudo).hexdigest()})

    try:
        with TemporaryDirectory(prefix='nexaltri-mudancas-') as temp, ambiente_temporario(Path(temp), args.postgresql) as dados:
            from django.conf import settings
            settings.MEDIA_ROOT = dados.midia
            settings.SECRET_KEY = secrets.token_urlsafe(64)
            settings.ALLOWED_HOSTS = ['127.0.0.1', 'localhost', 'testserver']
            settings.EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
            settings.DEBUG = True
            import django
            django.setup()
            from django.contrib.auth.models import User
            from django.contrib.staticfiles.handlers import StaticFilesHandler
            from django.core.files.base import ContentFile
            from django.core.management import call_command
            from django.core.wsgi import get_wsgi_application
            from django.db import connections
            from django.test import override_settings
            from django.urls import reverse
            from django.utils import timezone
            from helpdesk.backups import digest
            from helpdesk.models import (Equipe, IntegranteEquipe, LocalAtivo, Ativo, Chamado, Problema,
                Mudanca, DecisaoMudanca, ExecucaoMudanca, EventoMudanca, RevisaoMudanca)
            from helpdesk.mudancas import (PLANO, criar_mudanca, editar_mudanca, transicionar_mudanca,
                distribuir_mudanca, vincular_mudanca, avaliar_autorizacao, autorizacao_vigente)
            from PIL import Image
            call_command('migrate', interactive=False, verbosity=0)
            senha = secrets.token_urlsafe(24)
            usuarios = {}
            for nome in ('admin', 'autor', 'executor', 'coord', 'membro', 'destino', 'cliente', 'inativo'):
                usuarios[nome] = User.objects.create_user('mud.homol.'+nome, password=senha,
                    first_name='Homologação', last_name=nome, is_staff=nome != 'cliente',
                    is_superuser=nome == 'admin', is_active=nome != 'inativo')
            origem = Equipe.objects.create(nome='MUD — Atendimento')
            destino = Equipe.objects.create(nome='MUD — Infraestrutura')
            for nome in ('autor', 'executor', 'coord', 'membro'):
                IntegranteEquipe.objects.create(equipe=origem, usuario=usuarios[nome], coordenador=nome == 'coord')
            IntegranteEquipe.objects.create(equipe=destino, usuario=usuarios['destino'], coordenador=True)
            local = LocalAtivo.objects.create(nome='Laboratório MUD')
            ativo = Ativo.objects.create(patrimonio='MUD-HF-01', nome='Roteador fictício', local=local, equipe=origem)
            alheio = Ativo.objects.create(patrimonio='MUD-ALHEIO', nome='Restrito ao destino', local=local, equipe=destino)
            baixado = Ativo.objects.create(patrimonio='MUD-BAIXADO', nome='Ativo baixado', local=local, equipe=origem, status='baixado')
            prb = Problema.objects.create(titulo='PRB-MUD-PRIVADO', descricao='Não copiar para planos',
                sintoma='Recorrência fictícia', equipe=origem, criado_por=usuarios['autor'])
            ticket = Chamado.objects.create(titulo='Atendimento preservado MUD', descricao='Fictício',
                solicitante=usuarios['cliente'], tecnico=usuarios['executor'], equipe=origem)
            imagem = io.BytesIO(); Image.new('RGB', (32, 32), '#14b8a6').save(imagem, 'PNG')
            ticket.anexo.save('evidencia-mud.png', ContentFile(imagem.getvalue()))
            banco, midia = dados.origem, dados.midia
            ler, retrato = dados.ler, dados.retrato
            preservados = {t: ler(banco, f'SELECT * FROM {t} ORDER BY id') for t in
                ('helpdesk_chamado', 'helpdesk_problema', 'helpdesk_ativo', 'helpdesk_notificacao', 'helpdesk_cicloatendimento')}
            inicio = timezone.now()+timedelta(minutes=10)
            cdn = {}

            @contextmanager
            def servir(db_path, media_path):
                connections.close_all()
                settings.DATABASES['default']['NAME'] = db_path
                connections['default'].settings_dict['NAME'] = db_path
                with override_settings(MEDIA_ROOT=media_path):
                    servidor = make_server('127.0.0.1', 0, StaticFilesHandler(get_wsgi_application()), handler_class=Silencioso)
                    def atender():
                        try:
                            servidor.serve_forever()
                        finally:
                            connections.close_all()
                    thread = Thread(target=atender, daemon=True); thread.start()
                    try:
                        yield f'http://127.0.0.1:{servidor.server_port}'
                    finally:
                        servidor.shutdown(); servidor.server_close(); thread.join(timeout=5)
                        connections.close_all()

            def recurso(route):
                url = route.request.url
                if url not in cdn:
                    with urlopen(url, timeout=30) as resposta:
                        cdn[url] = resposta.read(), resposta.headers.get_content_type()
                conteudo, tipo = cdn[url]
                route.fulfill(status=200, body=conteudo, content_type=tipo, headers={'Access-Control-Allow-Origin': '*'})

            def entrar(browser, base, nome, **opcoes):
                ctx = browser.new_context(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce', **opcoes)
                ctx.route('https://cdn.jsdelivr.net/**', recurso)
                page = ctx.new_page()
                page.on('pageerror', lambda erro: erros_js.append(str(erro)))
                page.goto(base+reverse('login'))
                page.locator('#floatingInput').fill(usuarios[nome].username)
                page.locator('#floatingPassword').fill(senha)
                page.get_by_role('button', name=re.compile('ENTRAR')).click()
                if nome != 'inativo':
                    page.wait_for_url(lambda url: '/contas/login/' not in url)
                return ctx, page

            def ver(page, base, m):
                return page.goto(base+reverse('detalhe_mudanca', args=[m.pk]))

            def acao(page, base, m, nome, *, status=200, **campos):
                ver(page, base, m)
                if status == 400 and page.locator(f'#id_mud_transicao_acao option[value="{nome}"][disabled]').count():
                    # Exercita POST direto: a indisponibilidade no HTML não é autorização.
                    resposta = post_acao(page, base, m, nome, **campos)
                    assert resposta.status == 400
                    m.refresh_from_db()
                    return
                page.locator('#id_mud_transicao_acao').select_option(nome)
                page.get_by_role('button', name='Preparar ação', exact=True).click()
                extras = page.locator('form[aria-label="Ação da mudança"] details')
                if extras.count() and extras.get_attribute('open') is None:
                    extras.locator('summary').click()
                page.locator('#id_mud_transicao_motivo').fill('Evidência fictícia de homologação '+nome)
                for c, v in campos.items():
                    campo = page.locator('#id_mud_transicao_'+c)
                    campo.check() if v is True else campo.fill(v)
                with page.expect_response(lambda r: r.request.method == 'POST' and r.url.endswith('/acao/')) as resposta:
                    page.get_by_role('button', name='Registrar ação', exact=True).click()
                assert resposta.value.status == status, (nome, resposta.value.status, page.content()[-3000:])
                if status == 302:
                    expect(page.get_by_role('heading', name='Plano de trabalho', exact=True)).to_be_visible()
                m.refresh_from_db()

            def post_acao(page, base, m, nome, **campos):
                token = page.locator('input[name="csrfmiddlewaretoken"]').first.input_value()
                return page.context.request.post(base+reverse('acao_mudanca', args=[m.pk]), form={
                    'csrfmiddlewaretoken': token, 'versao_atual': str(m.versao),
                    'intencao': 'registrar_acao', 'acao': nome, 'motivo': 'Verificação fictícia de POST direto', **campos})

            def estado_mudancas():
                return {modelo.__name__: list(modelo.objects.order_by('pk').values())
                    for modelo in (Mudanca, EventoMudanca, RevisaoMudanca, DecisaoMudanca)}

            def nova(titulo, autor='autor'):
                return criar_mudanca(usuarios[autor], dict(titulo=titulo, objetivo='PLANO-MUD-PRIVADO',
                    escopo='Laboratório', impacto='Interrupção fictícia', risco='medio', justificativa_risco='Ensaio isolado',
                    janela_inicio=inicio, janela_fim=inicio+timedelta(hours=1), plano_execucao='Aplicar configuração',
                    plano_validacao='Conferir conectividade', plano_reversao='Restaurar configuração',
                    equipe=origem, responsavel=usuarios['executor'], versao_atual=0))

            def preparada(titulo):
                m = nova(titulo)
                for nome, ator in (('submeter', 'autor'), ('aprovar', 'coord')):
                    m = transicionar_mudanca(m.pk, usuarios[ator], dict(versao_atual=m.versao, acao=nome, motivo='Preparação fictícia'))
                with patch('helpdesk.mudancas.timezone.now', return_value=inicio):
                    m = transicionar_mudanca(m.pk, usuarios['executor'], dict(versao_atual=m.versao, acao='iniciar', motivo='Preparação fictícia'))
                return m

            with servir(banco, midia) as base, sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                try:
                    autor_ctx, autor = entrar(browser, base, 'autor')
                    executor_ctx, executor = entrar(browser, base, 'executor')
                    coord_ctx, coord = entrar(browser, base, 'coord')
                    admin_ctx, admin = entrar(browser, base, 'admin')
                    cliente_ctx, cliente = entrar(browser, base, 'cliente')
                    destino_ctx, destino_page = entrar(browser, base, 'destino')
                    with etapa('MUD-01', 'Rascunho gradual, acesso por equipe e layouts desktop/celular'):
                        autor.goto(base+reverse('criar_mudanca')+f'?equipe={origem.pk}')
                        autor.locator('#id_titulo').fill('Homologação MUD: configuração planejada')
                        autor.get_by_role('button', name='Salvar planejamento', exact=True).click()
                        expect(autor.get_by_role('heading', name='Plano de trabalho')).to_be_visible()
                        m = Mudanca.objects.get(pk=int(re.search(r'/mudancas/(\d+)/', autor.url).group(1)))
                        assert m.responsavel_id is None
                        expect(autor.get_by_text('Executor: A definir', exact=False)).to_be_visible()
                        assert ver(autor, base, m).status == 200
                        rascunho_sem_executor['cadastro_e_detalhe'] = True
                        capturar(autor, '00-rascunho-sem-executor-detalhe')
                        assert autor.goto(base+reverse('listar_mudancas')).status == 200
                        linha = autor.get_by_role('row').filter(has_text=m.titulo)
                        expect(linha).to_contain_text('Sem executor')
                        rascunho_sem_executor['fila'] = True
                        capturar(autor, '00-rascunho-sem-executor-fila')
                        ver(admin, base, m)
                        admin.get_by_role('link', name='Responsabilidade', exact=True).click()
                        admin.locator('#id_mud_distribuir_responsavel').select_option(str(usuarios['executor'].pk))
                        admin.locator('#id_mud_distribuir_motivo').fill('Atribuição posterior ao rascunho fictício sem executor')
                        admin.get_by_role('button', name='Salvar responsabilidade', exact=True).click()
                        expect(admin.get_by_role('heading', name='Plano de trabalho')).to_be_visible()
                        m.refresh_from_db()
                        assert m.responsavel_id == usuarios['executor'].pk
                        assert usuarios['admin'].pk in m.autores_plano
                        assert usuarios['coord'].pk not in m.autores_plano
                        rascunho_sem_executor['atribuicao_posterior'] = True
                        ver(autor, base, m)
                        assert destino_ctx.request.get(autor.url).status == cliente_ctx.request.get(autor.url).status == 404
                        inativo_ctx, inativo = entrar(browser, base, 'inativo')
                        assert '/contas/login/' in inativo.url
                        assert inativo_ctx.request.get(autor.url, max_redirects=0).status == 302
                        capturar(autor, '01-planejamento-desktop')
                        autor.set_viewport_size({'width': 390, 'height': 844})
                        assert autor.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                        capturar(autor, '02-planejamento-celular')
                        autor.set_viewport_size({'width': 1440, 'height': 1000})
                    with etapa('MUD-02', 'Plano completo, recusa incompleta e vínculos restritos sem duplicação'):
                        acao(autor, base, m, 'submeter', status=400)
                        autor.get_by_role('link', name='Editar planejamento', exact=True).click()
                        for c, v in {'objetivo': 'PLANO-MUD-PRIVADO', 'escopo': 'Rede fictícia', 'impacto': 'Laboratório',
                                'justificativa_risco': 'Ensaio isolado', 'plano_execucao': 'Configurar equipamento',
                                'plano_validacao': 'Conferir três conexões', 'plano_reversao': 'Restaurar configuração',
                                'janela_inicio': timezone.localtime(inicio).strftime('%Y-%m-%dT%H:%M'),
                                'janela_fim': timezone.localtime(inicio+timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M')}.items():
                            autor.locator('#id_'+c).fill(v)
                        autor.locator('#id_risco').select_option('medio')
                        autor.get_by_role('button', name='Salvar planejamento', exact=True).click()
                        for tipo, alvo in (('problema', prb), ('ativo', ativo), ('ativo', ativo)):
                            ver(autor, base, m)
                            label = 'Relacionar PRB' if tipo == 'problema' else 'Relacionar ativo'
                            autor.locator('summary').filter(has_text=re.compile('^'+label+'$')).click()
                            seletor = autor.locator('#id_mud_vinculo_'+tipo+'_alvo')
                            assert not seletor.locator(f'option[value="{alheio.pk}"]').count() if tipo == 'ativo' else True
                            if tipo == 'ativo':
                                assert not seletor.locator(f'option[value="{baixado.pk}"]').count()
                            seletor.select_option(str(alvo.pk))
                            autor.locator('#id_mud_vinculo_'+tipo+'_motivo').fill('Referência fictícia')
                            autor.get_by_role('button', name=label, exact=True).click()
                        assert m.vinculos_ativos.count() == m.vinculos_problemas.count() == 1
                    with etapa('MUD-03', 'Submissão congelada, autoaprovação recusada e decisão independente'):
                        acao(autor, base, m, 'submeter', status=302)
                        for page in (autor, executor, admin):
                            ver(page, base, m)
                            assert page.locator('#id_mud_transicao_acao option[value="aprovar"]').count() == 0
                        propria = nova('Plano criado pelo administrador', 'admin')
                        acao(admin, base, propria, 'submeter', status=302)
                        assert admin.locator('#id_mud_transicao_acao option[value="aprovar"]').count() == 0
                        acao(coord, base, m, 'aprovar', status=302)
                        primeira = m.revisao_atual.plano.copy()
                        assert DecisaoMudanca.objects.filter(revisao=m.revisao_atual).count() == 1
                        capturar(coord, '03-aprovacao-independente')
                    with etapa('MUD-04', 'Replanejamento invalida decisão; reprovação e retirada preservam revisões'):
                        acao(autor, base, m, 'replanejar', status=302)
                        assert m.revisoes.get(numero=1).situacao == 'invalidada'
                        acao(autor, base, m, 'submeter', status=302)
                        acao(coord, base, m, 'reprovar', status=302)
                        acao(autor, base, m, 'replanejar', status=302)
                        acao(autor, base, m, 'submeter', status=302)
                        acao(autor, base, m, 'replanejar', status=302)
                        assert m.revisoes.get(numero=3).situacao == 'retirada'
                        acao(autor, base, m, 'submeter', status=302)
                        acao(coord, base, m, 'aprovar', status=302)
                        assert m.revisoes.get(numero=1).plano == primeira and m.revisoes.count() == 4
                    with etapa('MUD-05', 'Fronteiras da janela, aprovador revogado e conflito conservam autorização'):
                        acao(executor, base, m, 'iniciar', status=400)
                        with patch('helpdesk.mudancas.timezone.now', return_value=m.janela_fim):
                            acao(executor, base, m, 'iniciar', status=400)
                        vinculo_coord = IntegranteEquipe.objects.get(equipe=origem, usuario=usuarios['coord'])
                        vinculo_coord.coordenador = False; vinculo_coord.save()
                        with patch('helpdesk.mudancas.timezone.now', return_value=m.janela_inicio):
                            acao(executor, base, m, 'iniciar', status=400)
                        vinculo_coord.coordenador = True; vinculo_coord.save()
                        ver(autor, base, m)
                        antigo = autor.locator('#id_mud_nota_versao_atual').input_value()
                        ver(coord, base, m)
                        coord.locator('#id_mud_nota_texto').fill('Nota concorrente preservada')
                        coord.get_by_role('button', name='Registrar nota interna', exact=True).click()
                        autor.locator('#id_mud_nota_texto').fill('Preenchimento antigo preservado')
                        with autor.expect_response(lambda r: r.request.method == 'POST' and r.url.endswith('/nota/')) as resposta:
                            autor.get_by_role('button', name='Registrar nota interna', exact=True).click()
                        assert resposta.value.status == 409
                        expect(autor.locator('#id_mud_nota_texto')).to_have_value('Preenchimento antigo preservado')
                        assert autor.locator('#id_mud_nota_versao_atual').input_value() == antigo
                        with patch('helpdesk.mudancas.timezone.now', return_value=m.janela_inicio):
                            acao(executor, base, m, 'iniciar', status=302)
                    with etapa('MUD-06', 'Validação real e aceite independente preservam os registros relacionados'):
                        acao(executor, base, m, 'validar', status=400)
                        acao(executor, base, m, 'validar', status=302, relato_execucao='Configuração fictícia aplicada e registrada')
                        assert executor.locator('#id_mud_transicao_acao option[value="concluir"]').count() == 0
                        acao(coord, base, m, 'concluir', status=400)
                        acao(coord, base, m, 'concluir', status=302, validacao='Três conexões fictícias conferidas', resultado_confirmado=True)
                        assert m.estado == 'concluida' and not coord.locator('form[aria-label="Ação da mudança"]').count()
                        for tabela, esperado in preservados.items():
                            assert ler(banco, f'SELECT * FROM {tabela} ORDER BY id') == esperado, tabela
                        capturar(coord, '04-conclusao-validada')
                    with etapa('MUD-07', 'Reversão aceita e falha separada com impacto residual e encaminhamento'):
                        for resultado in ('revertida', 'falhou'):
                            outra = preparada('Homologação MUD: '+resultado)
                            ver(executor, base, outra)
                            assert not executor.locator('#id_mud_transicao_acao option[value="cancelar"]').count()
                            acao(executor, base, outra, 'reverter', status=302, relato_execucao='Intervenção fictícia com erro')
                            acao(coord, base, outra, resultado, status=400)
                            acao(coord, base, outra, resultado, status=302, relato_reversao='Configuração anterior reaplicada ou tentada',
                                validacao='Resultado fictício conferido', resultado_confirmado=True,
                                impacto_residual='Indisponibilidade fictícia', encaminhamento='Investigar em atendimento separado')
                            assert ExecucaoMudanca.objects.get(mudanca=outra).resultado == resultado
                        capturar(coord, '05-falha-com-encaminhamento')
                    with etapa('MUD-08', 'Passagem de executor preserva participantes; transferência revoga acesso e redige PRBs'):
                        corrente = preparada('Homologação MUD: passagem de executor')
                        coord.goto(base+reverse('distribuir_mudanca', args=[corrente.pk]))
                        coord.locator('#id_mud_distribuir_responsavel').select_option(str(usuarios['membro'].pk))
                        coord.locator('#id_mud_distribuir_motivo').fill('Passagem fictícia documentada')
                        coord.get_by_role('button', name='Salvar responsabilidade', exact=True).click()
                        assert ExecucaoMudanca.objects.get(mudanca=corrente).participantes.count() == 2
                        admin.goto(base+reverse('editar_usuario', args=[usuarios['membro'].pk]))
                        expect(admin.get_by_role('link', name=re.compile('Homologação MUD: passagem de executor'))).to_be_visible()
                        rascunho = nova('Homologação MUD: transferência de equipe')
                        from helpdesk.mudancas import vincular_mudanca
                        vincular_mudanca(rascunho.pk, usuarios['autor'], {'versao_atual': 1, 'motivo': 'Referência fictícia'}, 'problema', prb.pk)
                        admin.goto(base+reverse('distribuir_mudanca', args=[rascunho.pk])+f'?equipe={destino.pk}')
                        admin.locator('#id_mud_distribuir_responsavel').select_option(str(usuarios['destino'].pk))
                        admin.locator('#id_mud_distribuir_motivo').fill('Transferência fictícia antes da submissão')
                        admin.get_by_role('button', name='Salvar responsabilidade', exact=True).click()
                        assert autor_ctx.request.get(admin.url).status == 404
                        ver(destino_page, base, rascunho)
                        expect(destino_page.get_by_text('Referência indisponível').first).to_be_visible()
                        assert prb.titulo not in destino_page.content()
                        recuperavel = nova('Homologação MUD: planejamento recuperável')
                    with etapa('MUD-09', 'Filtros e CSV real conciliados, fórmulas protegidas e Admin somente consulta'):
                        formula = nova('=Homologação MUD: fórmula literal')
                        assert executor_ctx.request.get(base+reverse('exportar_mudancas')).status == 403
                        admin.goto(base+reverse('listar_mudancas')+'?q=Homologação+MUD&estado=concluida')
                        with admin.expect_download() as evento:
                            admin.get_by_role('link', name='Exportar CSV', exact=True).click()
                        arquivo = saida/'mudancas.csv'; evento.value.save_as(arquivo)
                        linhas = list(csv.DictReader(io.StringIO(arquivo.read_text(encoding='utf-8-sig')), delimiter=';'))
                        assert len(linhas) == 1 and linhas[0]['Mudança'] == str(m.pk) and linhas[0]['Revisão'] == '4'
                        assert 'PLANO-MUD-PRIVADO' not in arquivo.read_text(encoding='utf-8-sig') and prb.titulo not in arquivo.read_text(encoding='utf-8-sig')
                        exportado = admin_ctx.request.get(base+reverse('exportar_mudancas')+'?q=fórmula').body().decode('utf-8-sig')
                        assert '\t=Homologação' in exportado
                        admin.goto(base+reverse('admin:helpdesk_mudanca_change', args=[m.pk]))
                        assert not admin.locator('input[name="_save"]').count() and not admin.get_by_role('link', name='Remover', exact=True).count()
                        admin.goto(base+reverse('listar_mudancas')+'?q=Homologação+MUD')
                        capturar(admin, '06-fila-e-filtros')
                        assert not erros_js, erros_js
                    with etapa('MUD-11', 'Checklist agregado do plano salvo, correções e consultas sem escrita'):
                        diagnostico = nova('Homologação MUD: checklist de prontidão')
                        diagnostico, _ = editar_mudanca(diagnostico.pk, usuarios['autor'], dict(
                            versao_atual=diagnostico.versao, objetivo='', impacto=''))
                        antes = estado_mudancas()
                        ver(autor, base, diagnostico)
                        checklist = autor.locator('section[aria-labelledby="prontidao-mud"]')
                        expect(checklist).to_contain_text('Planejamento salvo · Registro 2')
                        expect(checklist.locator('[data-prontidao="objetivo"]')).to_contain_text('Pendente')
                        expect(checklist.locator('[data-prontidao="impacto"]')).to_contain_text('Pendente')
                        expect(autor.locator('#id_mud_transicao_acao option[value="submeter"]')).to_be_disabled()
                        expect(autor.locator('#id_mud_transicao_acao')).to_have_value('')
                        assert estado_mudancas() == antes
                        capturar(autor, '08-checklist-pendencias')
                        autor.set_viewport_size({'width': 390, 'height': 844})
                        assert autor.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                        capturar(autor, '08b-checklist-celular')
                        checklist.get_by_role('link', name='Corrigir justificativa e objetivo', exact=True).focus()
                        autor.keyboard.press('Enter')
                        expect(autor.locator('#id_objetivo')).to_be_visible()
                        autor.locator('#id_objetivo').fill('Plano fictício pronto para revisão')
                        autor.locator('#id_impacto').fill('Impacto restrito ao laboratório')
                        expect(autor.locator('#id_impacto')).to_have_value('Impacto restrito ao laboratório')
                        with autor.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/editar/')) as resposta_plano:
                            autor.get_by_role('button', name='Salvar planejamento', exact=True).click()
                        assert resposta_plano.value.status==302
                        diagnostico.refresh_from_db()
                        assert diagnostico.impacto=='Impacto restrito ao laboratório', 'O impacto preenchido precisa ser conservado ao salvar.'
                        expect(autor.get_by_text('Pronto para submeter.', exact=True)).to_be_visible()
                        expect(autor.locator('#id_mud_transicao_acao option[value="submeter"]')).to_be_enabled()
                        diagnostico.refresh_from_db()
                        autor.set_viewport_size({'width': 1440, 'height': 1000})
                        preparacao_revisao['checklist'] = True
                    with etapa('MUD-12', 'Equipe preserva cadastro e motivo de distribuição sem JavaScript ou gravação'):
                        semjs_ctx, semjs = entrar(browser, base, 'admin', java_script_enabled=False)
                        try:
                            semjs.goto(base+reverse('criar_mudanca')+f'?equipe={origem.pk}')
                            titulo = 'Formulário fictício ainda não salvo'
                            objetivo = '<b>Texto literal preservado</b>\n' + 'Preenchimento fictício. ' * 40
                            semjs.locator('#id_titulo').fill(titulo)
                            semjs.locator('#id_objetivo').fill(objetivo)
                            semjs.locator('#id_risco').select_option('alto')
                            semjs.locator('#id_janela_inicio').fill(timezone.localtime(inicio).strftime('%Y-%m-%dT%H:%M'))
                            semjs.locator('#id_responsavel').select_option(str(usuarios['executor'].pk))
                            semjs.locator('#id_equipe').select_option(str(destino.pk))
                            antes = estado_mudancas()
                            semjs.get_by_role('button', name='Carregar executores', exact=True).focus()
                            semjs.keyboard.press('Enter')
                            expect(semjs.locator('#id_titulo')).to_have_value(titulo)
                            expect(semjs.locator('#id_objetivo')).to_have_value(objetivo)
                            expect(semjs.locator('#id_risco')).to_have_value('alto')
                            expect(semjs.locator('#id_responsavel')).to_have_value('')
                            assert titulo not in semjs.url and objetivo not in semjs.url
                            token = semjs.locator('input[name="csrfmiddlewaretoken"]').first.input_value()
                            invalido = semjs_ctx.request.post(base+reverse('criar_mudanca'), form={
                                'csrfmiddlewaretoken': token, 'intencao': 'carregar_executores',
                                'equipe': '999999999', 'versao_atual': '0', 'titulo': titulo})
                            assert invalido.status == 400 and titulo in invalido.text()
                            assert estado_mudancas() == antes
                            capturar(semjs, '09-preenchimento-preservado')
                            semjs.goto(base+reverse('distribuir_mudanca', args=[diagnostico.pk]))
                            motivo = 'Motivo fictício\ncom preenchimento preservado'
                            semjs.locator('#id_mud_distribuir_motivo').fill(motivo)
                            semjs.locator('#id_mud_distribuir_equipe').select_option(str(destino.pk))
                            semjs.get_by_role('button', name='Carregar executores', exact=True).click()
                            expect(semjs.locator('#id_mud_distribuir_motivo')).to_have_value(motivo)
                            expect(semjs.locator('#id_mud_distribuir_responsavel')).to_have_value('')
                            expect(semjs.locator('#id_mud_distribuir_versao_atual')).to_have_value(str(diagnostico.versao))
                            assert estado_mudancas() == antes
                        finally:
                            semjs_ctx.close()
                        preparacao_revisao['preenchimento'] = True
                    with etapa('MUD-13', 'Independência explicada e revalidação após perder elegibilidade'):
                        sem_candidato = nova('Homologação MUD: sem aprovador', 'admin')
                        sem_candidato, _ = editar_mudanca(sem_candidato.pk, usuarios['coord'], dict(
                            versao_atual=sem_candidato.versao, objetivo='Coordenação também autora deste plano'))
                        ver(admin, base, sem_candidato)
                        expect(admin.locator('#id_mud_transicao_acao option[value="submeter"]')).to_be_disabled()
                        expect(admin.get_by_text('Não existe aprovador independente elegível.', exact=False).first).to_be_visible()
                        antes = estado_mudancas()
                        assert post_acao(admin, base, sem_candidato, 'submeter').status == 400
                        assert estado_mudancas() == antes
                        reavaliar = nova('Homologação MUD: elegibilidade atual', 'admin')
                        ver(admin, base, reavaliar)
                        expect(admin.locator('#id_mud_transicao_acao option[value="submeter"]')).to_be_enabled()
                        User.objects.filter(pk=usuarios['coord'].pk).update(is_active=False)
                        try:
                            antes = estado_mudancas()
                            assert post_acao(admin, base, reavaliar, 'submeter').status == 400
                            assert estado_mudancas() == antes
                        finally:
                            User.objects.filter(pk=usuarios['coord'].pk).update(is_active=True)
                        acao(admin, base, reavaliar, 'submeter', status=302)
                        assert reavaliar.revisoes.count() == 1
                        preparacao_revisao['independencia'] = True
                    with etapa('MUD-14', 'Histórico legível e legado, ausência de alteração e paginação sem escrita'):
                        historico = nova('Homologação MUD: histórico legível')
                        historico, _ = editar_mudanca(historico.pk, usuarios['autor'], dict(
                            versao_atual=historico.versao, impacto='Impacto revisado', plano_validacao='Validação revisada'))
                        ver(autor, base, historico)
                        expect(autor.locator('.campos-alterados')).to_contain_text('Impacto previsto; Plano de validação')
                        capturar(autor, '10-historico-campos-alterados')
                        antes = estado_mudancas()
                        _, mudou = editar_mudanca(historico.pk, usuarios['autor'], dict(
                            versao_atual=historico.versao, impacto='Impacto revisado', plano_validacao='Validação revisada'))
                        assert not mudou and estado_mudancas() == antes
                        for numero in range(20):
                            historico, _ = editar_mudanca(historico.pk, usuarios['autor'], dict(
                                versao_atual=historico.versao, titulo=f'Histórico fictício {numero}'))
                            EventoMudanca.objects.filter(mudanca=historico, versao=historico.versao).update(
                                alteracoes={} if numero % 2 else {'<script>chave não apresentada</script>': {'alterado': True}})
                        antes = estado_mudancas()
                        ver(autor, base, historico)
                        expect(autor.get_by_text('A lista de campos alterados não está disponível neste registro.', exact=True).first).to_be_visible()
                        assert '<script>chave não apresentada</script>' not in autor.content()
                        autor.goto(base+reverse('detalhe_mudanca', args=[historico.pk])+'?eventos_page=2')
                        expect(autor.get_by_role('heading', name='Histórico da mudança')).to_be_visible()
                        assert estado_mudancas() == antes
                        assert destino_ctx.request.get(autor.url).status == cliente_ctx.request.get(autor.url).status == 404
                        preparacao_revisao['historico'] = True
                        assert not erros_js, erros_js
                    with etapa('MUD-15', 'Condições de início, atualização sem JavaScript e revalidação da janela'):
                        inicio_mud = nova('Homologação MUD: condições para iniciar')
                        for nome, ator in (('submeter', 'autor'), ('aprovar', 'coord')):
                            inicio_mud = transicionar_mudanca(inicio_mud.pk, usuarios[ator], dict(
                                versao_atual=inicio_mud.versao, acao=nome, motivo='Autorização fictícia'))
                        inicio_ctx, inicio_page = entrar(browser, base, 'executor', java_script_enabled=False)
                        try:
                            antes = retrato(banco)
                            ver(inicio_page, base, inicio_mud)
                            condicoes = inicio_page.locator('section[aria-labelledby="inicio-mud"]')
                            expect(condicoes).to_contain_text('A janela ainda não abriu.')
                            expect(inicio_page.locator('#id_mud_transicao_acao option[value="iniciar"]')).to_be_disabled()
                            with patch('helpdesk.mudancas.timezone.now', return_value=inicio_mud.janela_inicio):
                                condicoes.get_by_role('button', name='Atualizar avaliação de início').focus()
                                inicio_page.keyboard.press('Enter')
                                expect(condicoes).to_contain_text('A janela está aberta.')
                                expect(inicio_page.locator('#id_mud_transicao_acao option[value="iniciar"]')).to_be_enabled()
                            capturar(inicio_page, '11-inicio-janela-aberta')
                            with patch('helpdesk.mudancas.timezone.now', return_value=inicio_mud.janela_fim):
                                assert post_acao(inicio_page, base, inicio_mud, 'iniciar').status == 400
                                ver(inicio_page, base, inicio_mud)
                                expect(condicoes).to_contain_text('A janela terminou.')
                                expect(inicio_page.locator('#id_mud_transicao_acao option[value="iniciar"]')).to_be_disabled()
                            inicio_page.set_viewport_size({'width': 390, 'height': 844})
                            assert inicio_page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                            capturar(inicio_page, '11b-inicio-celular')
                            assert retrato(banco) == antes
                        finally:
                            inicio_ctx.close()
                        execucao_revisoes['inicio'] = True
                    with etapa('MUD-16', 'Preparar e trocar ação preserva valores; requisitos agregados e registro sem JavaScript'):
                        orientada = preparada('Homologação MUD: ação orientada')
                        orientada_ctx, orientada_page = entrar(browser, base, 'executor', java_script_enabled=False)
                        aceite_ctx, aceite_page = entrar(browser, base, 'coord', java_script_enabled=False)
                        try:
                            ver(orientada_page, base, orientada)
                            antes = retrato(banco)
                            form = orientada_page.locator('form[aria-label="Ação da mudança"]')
                            expect(form.locator('select')).to_have_value('')
                            form.locator('details summary').click()
                            motivo = 'Motivo fictício preservado\ncom duas linhas'
                            valores = {c: '<b>Registro literal</b>\n'+c for c in
                                ('relato_execucao', 'validacao', 'relato_reversao', 'impacto_residual', 'encaminhamento')}
                            form.locator('#id_mud_transicao_motivo').fill(motivo)
                            for c, valor in valores.items():
                                form.locator('#id_mud_transicao_'+c).fill(valor)
                            form.locator('#id_mud_transicao_resultado_confirmado').check()
                            for nome in ('reverter', 'validar'):
                                form.locator('select').select_option(nome)
                                form.get_by_role('button', name='Preparar ação', exact=True).focus()
                                orientada_page.keyboard.press('Enter')
                                expect(form.locator('#id_mud_transicao_motivo')).to_have_value(motivo)
                                for c, valor in valores.items():
                                    expect(form.locator('#id_mud_transicao_'+c)).to_have_value(valor)
                                expect(form.locator('#id_mud_transicao_resultado_confirmado')).to_be_checked()
                                expect(form.locator('#id_mud_transicao_versao_atual')).to_have_value(str(orientada.versao))
                            assert retrato(banco) == antes
                            capturar(orientada_page, '12-preparacao-acao-sem-javascript')
                            acao(orientada_page, base, orientada, 'relato', status=302, relato_execucao='Aplicação fictícia registrada')
                            acao(orientada_page, base, orientada, 'validar', status=302)
                            acao(aceite_page, base, orientada, 'concluir', status=400)
                            expect(aceite_page.locator('form[aria-label="Ação da mudança"]')).to_contain_text('Validação realizada')
                            expect(aceite_page.locator('form[aria-label="Ação da mudança"] .errorlist')).to_have_count(2)
                            capturar(aceite_page, '12b-pendencias-agregadas')
                            acao(aceite_page, base, orientada, 'concluir', status=302,
                                validacao='Validação fictícia independente', resultado_confirmado=True)
                            assert orientada.estado == 'concluida'
                        finally:
                            orientada_ctx.close(); aceite_ctx.close()
                        execucao_revisoes['acoes'] = True
                    with etapa('MUD-17', 'Finais e cancelamento exibem marcos registrados sem preencher datas antigas'):
                        cancelada = nova('Homologação MUD: cancelada sem execução')
                        cancelada = transicionar_mudanca(cancelada.pk, usuarios['autor'], dict(
                            versao_atual=cancelada.versao, acao='cancelar', motivo='Cancelamento fictício'))
                        finais = list(Mudanca.objects.filter(estado__in=['concluida', 'revertida', 'falhou']).order_by('pk'))
                        antes = retrato(banco)
                        for final in finais:
                            ver(coord, base, final)
                            resumo = coord.locator('section[aria-labelledby="execucao-mud"]')
                            expect(resumo).to_contain_text('Resultado ')
                            expect(resumo).to_contain_text('Encerramento ')
                            expect(resumo).to_contain_text('Aceite por Homologação coord')
                            expect(resumo).to_contain_text('Envio para validação:')
                            assert not coord.locator('form[aria-label="Ação da mudança"]').count()
                            execucao_final = ExecucaoMudanca.objects.get(mudanca=final)
                            if final.estado in ('revertida', 'falhou'):
                                assert execucao_final.fim_execucao is None
                                expect(resumo).to_contain_text('Envio para validação: Não registrado neste fluxo')
                        capturar(coord, '13-encerramento-e-marcos')
                        ver(autor, base, cancelada)
                        expect(autor.get_by_text('Cancelada antes da execução. Não há execução a encerrar.', exact=True)).to_be_visible()
                        assert not ExecucaoMudanca.objects.filter(mudanca=cancelada).exists()
                        assert retrato(banco) == antes
                        execucao_revisoes['encerramento'] = True
                    with etapa('MUD-18', 'Comparação de revisões antigas, legados, escape e acesso atual das referências'):
                        comparavel = nova('Homologação MUD: comparar revisões congeladas')
                        from helpdesk.mudancas import vincular_mudanca, distribuir_mudanca
                        comparavel, _ = vincular_mudanca(comparavel.pk, usuarios['autor'], dict(
                            versao_atual=comparavel.versao, motivo='Referência fictícia'), 'problema', prb.pk)
                        for numero in range(1, 23):
                            comparavel = transicionar_mudanca(comparavel.pk, usuarios['autor'], dict(
                                versao_atual=comparavel.versao, acao='submeter', motivo='Congelar revisão fictícia'))
                            if numero < 22:
                                comparavel = transicionar_mudanca(comparavel.pk, usuarios['autor'], dict(
                                    versao_atual=comparavel.versao, acao='replanejar', motivo='Rever plano fictício'))
                                comparavel, _ = editar_mudanca(comparavel.pk, usuarios['autor'], dict(
                                    versao_atual=comparavel.versao, objetivo='<script>literal fictício</script>\n'+str(numero)))
                        legada = comparavel.revisoes.get(numero=1)
                        legada.plano.pop('impacto'); legada.plano['janela_inicio'] = 'data-legada-inválida'
                        legada.plano['chave_desconhecida'] = 'INTERNO-NAO-EXIBIR'
                        legada.save(update_fields=['plano'])  # Somente a massa fictícia deste roteiro.
                        antes = retrato(banco)
                        url_comparar = base+reverse('comparar_revisoes_mudanca', args=[comparavel.pk])
                        autor.goto(url_comparar)
                        expect(autor.locator('#id_revisao_a')).to_have_value('21')
                        expect(autor.locator('#id_revisao_b')).to_have_value('22')
                        autor.locator('#id_revisao_a').select_option('1')
                        autor.get_by_role('button', name='Comparar revisões', exact=True).focus()
                        autor.keyboard.press('Enter')
                        expect(autor.locator('[data-campo="objetivo"]')).to_contain_text('Alterado')
                        expect(autor.locator('[data-campo="impacto"]')).to_contain_text('Comparação indisponível')
                        expect(autor.locator('[data-campo="janela_inicio"]')).to_contain_text('Comparação indisponível')
                        expect(autor.locator('[data-campo="objetivo"]')).to_contain_text('<script>literal fictício</script>')
                        assert not autor.locator('script').filter(has_text='literal fictício').count()
                        assert 'INTERNO-NAO-EXIBIR' not in autor.content()
                        capturar(autor, '14-comparacao-revisoes-antigas')
                        autor.set_viewport_size({'width': 390, 'height': 844})
                        assert autor.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                        capturar(autor, '14b-comparacao-celular')
                        autor.set_viewport_size({'width': 1440, 'height': 1000})
                        autor.goto(url_comparar+'?revisao_a=22&revisao_b=1')
                        expect(autor.locator('#id_revisao_a')).to_have_value('22')
                        autor.goto(url_comparar+'?revisao_a=22&revisao_b=22')
                        expect(autor.get_by_text('A mesma revisão foi selecionada nas duas colunas.', exact=False)).to_be_visible()
                        assert destino_ctx.request.get(url_comparar).status == cliente_ctx.request.get(url_comparar).status == 404
                        assert retrato(banco) == antes
                        comparavel = transicionar_mudanca(comparavel.pk, usuarios['autor'], dict(
                            versao_atual=comparavel.versao, acao='replanejar', motivo='Transferência fictícia'))
                        comparavel, _ = distribuir_mudanca(comparavel.pk, usuarios['admin'], dict(
                            versao_atual=comparavel.versao, equipe=destino, responsavel=usuarios['destino'], motivo='Transferência fictícia'))
                        antes = retrato(banco)
                        assert autor_ctx.request.get(url_comparar).status == 404
                        destino_page.goto(url_comparar)
                        expect(destino_page.get_by_text('Referência indisponível').first).to_be_visible()
                        assert prb.titulo not in destino_page.content()
                        assert retrato(banco) == antes
                        execucao_revisoes['comparacao'] = True
                        assert not erros_js, erros_js
                    with etapa('MUD-19', 'Relatos opcionais visíveis e confirmação fiel da gravação ou ausência de alteração'):
                        relato = preparada('V124: relatos e confirmação')
                        ver(executor, base, relato)
                        executor.locator('#id_mud_transicao_acao').select_option('relato')
                        executor.get_by_role('button', name='Preparar ação', exact=True).click()
                        for campo in ('relato_execucao','validacao','relato_reversao','impacto_residual','encaminhamento'):
                            expect(executor.locator('#id_mud_transicao_'+campo)).to_be_visible()
                        expect(executor.get_by_text('Opcional nesta ação.', exact=False)).to_have_count(5)
                        antes, assinatura = retrato(banco), dados.assinatura(banco)
                        acao(executor, base, relato, 'relato', status=302)
                        expect(executor.get_by_text('Nenhuma alteração necessária nos relatos.', exact=True)).to_be_visible()
                        expect(executor.get_by_text('Nenhuma alteração necessária nos relatos.', exact=True)).to_be_in_viewport()
                        assert executor.url.endswith('#conteudo-principal')
                        assert retrato(banco) == antes and dados.assinatura(banco) == assinatura
                        capturar(executor, '15-relato-sem-alteracao', inteira=False)
                        versao = relato.versao
                        acao(executor, base, relato, 'relato', status=302, relato_execucao='Trabalho fictício registrado uma vez.')
                        assert relato.versao == versao+1 and relato.eventos.filter(acao='relato').count() == 1
                        expect(executor.get_by_text('Registro incluído no histórico da mudança.', exact=True)).to_be_visible()
                        antes = retrato(banco)
                        assert post_acao(executor, base, relato, 'relato', versao_atual=str(versao)).status == 409
                        assert retrato(banco) == antes
                        consulta_relatos['relatos'] = True
                    with etapa('MUD-20', 'Retomada da ação, resumo acessível, conflito e teclado com e sem JavaScript'):
                        retomar = nova('V124: retomar formulário')
                        ver(autor, base, retomar)
                        autor.get_by_role('link', name='Editar planejamento', exact=True).click()
                        autor.locator('#id_objetivo').fill(('Plano longo fictício para conferir a navegação.\n'*40).strip())
                        autor.get_by_role('button', name='Salvar planejamento', exact=True).click()
                        retomar.refresh_from_db()
                        for nome, ator in (('submeter','autor'),('aprovar','coord')):
                            retomar = transicionar_mudanca(retomar.pk,usuarios[ator],dict(
                                versao_atual=retomar.versao,acao=nome,motivo='Preparação de navegação'))
                        with patch('helpdesk.mudancas.timezone.now',return_value=retomar.janela_inicio):
                            retomar = transicionar_mudanca(retomar.pk,usuarios['executor'],dict(
                                versao_atual=retomar.versao,acao='iniciar',motivo='Início fictício'))
                        ver(executor, base, retomar)
                        executor.locator('#id_mud_transicao_acao').select_option('validar')
                        antes = retrato(banco)
                        executor.get_by_role('button', name='Preparar ação', exact=True).click()
                        expect(executor.locator('#retorno-acao-mud')).to_be_focused()
                        assert executor.locator('#retorno-acao-mud').bounding_box()['y'] >= 0
                        assert retrato(banco) == antes
                        executor.locator('#id_mud_transicao_motivo').fill('Motivo preservado na recusa')
                        with executor.expect_response(lambda r: r.request.method=='POST' and r.url.endswith('/acao/')) as resposta:
                            executor.get_by_role('button', name='Registrar ação', exact=True).click()
                        assert resposta.value.status == 400
                        expect(executor.locator('#retorno-acao-mud')).to_be_focused()
                        executor.get_by_role('link',name='Execução realizada: Registre o que foi executado.',exact=True).focus()
                        executor.keyboard.press('Enter')
                        expect(executor.locator('#id_mud_transicao_relato_execucao')).to_be_focused()
                        executor.locator('#id_mud_transicao_relato_execucao').fill('Texto preservado em conflito')
                        token = executor.locator('input[name="csrfmiddlewaretoken"]').first.input_value()
                        assert executor_ctx.request.post(base+reverse('acao_mudanca',args=[retomar.pk]),form={
                            'csrfmiddlewaretoken':token,'versao_atual':str(retomar.versao),'intencao':'registrar_acao',
                            'acao':'relato','motivo':'Outra aba fictícia','relato_execucao':'Relato de outra aba'}).status == 200
                        with executor.expect_response(lambda r: r.request.method=='POST' and r.url.endswith('/acao/')) as resposta:
                            executor.get_by_role('button',name='Registrar ação',exact=True).click()
                        assert resposta.value.status == 409
                        expect(executor.locator('#retorno-acao-mud')).to_be_focused()
                        expect(executor.locator('#id_mud_transicao_relato_execucao')).to_have_value('Texto preservado em conflito')
                        executor.set_viewport_size({'width':390,'height':844})
                        executor.locator('#retorno-acao-mud').focus()
                        assert executor.evaluate('document.documentElement.scrollWidth <= innerWidth')
                        capturar(executor,'16-retomada-conflito-celular',inteira=False)
                        executor.set_viewport_size({'width':1440,'height':1000})
                        semjs_ctx, semjs = entrar(browser,base,'executor',java_script_enabled=False)
                        try:
                            retomar.refresh_from_db()
                            ver(semjs,base,retomar)
                            semjs.locator('#id_mud_transicao_acao').select_option('relato')
                            antes = retrato(banco)
                            semjs.get_by_role('button',name='Preparar ação',exact=True).focus()
                            semjs.keyboard.press('Enter')
                            expect(semjs.locator('#retorno-acao-mud')).to_be_in_viewport()
                            assert semjs.url.endswith('#retorno-acao-mud') and retrato(banco) == antes
                            expect(semjs.locator('#id_mud_transicao_relato_execucao')).to_have_value('Relato de outra aba')
                            capturar(semjs,'16b-retomada-sem-javascript',inteira=False)
                        finally:
                            semjs_ctx.close()
                        consulta_relatos['retomada'] = True
                    with etapa('MUD-21', 'Contexto de revisões e decisões, plural e referências com autorização atual'):
                        from helpdesk.mudancas import PLANO
                        contexto = nova('V124: contexto das revisões')
                        contexto,_ = vincular_mudanca(contexto.pk,usuarios['autor'],dict(versao_atual=contexto.versao,
                            motivo='Referência fictícia'),'problema',prb.pk)
                        for nome,ator in (('submeter','autor'),('reprovar','coord'),('replanejar','autor')):
                            contexto=transicionar_mudanca(contexto.pk,usuarios[ator],dict(versao_atual=contexto.versao,
                                acao=nome,motivo='Parecer fictício da primeira revisão'))
                        contexto,_=editar_mudanca(contexto.pk,usuarios['autor'],dict(
                            **{c:getattr(contexto,c) for c in PLANO if c!='objetivo'},objetivo='Objetivo da segunda revisão',
                            equipe=origem,responsavel=usuarios['executor'],versao_atual=contexto.versao))
                        for nome,ator in (('submeter','autor'),('aprovar','coord'),('replanejar','autor'),('submeter','autor'),('replanejar','autor')):
                            contexto=transicionar_mudanca(contexto.pk,usuarios[ator],dict(versao_atual=contexto.versao,
                                acao=nome,motivo='Parecer independente <fictício>'))
                        url=base+reverse('comparar_revisoes_mudanca',args=[contexto.pk])
                        antes = retrato(banco)
                        autor.goto(url+'?revisao_a=1&revisao_b=2')
                        a=autor.get_by_role('region',name='Contexto da revisão A',exact=True)
                        b=autor.get_by_role('region',name='Contexto da revisão B',exact=True)
                        expect(a).to_contain_text('Reprovada')
                        expect(b).to_contain_text('Invalidada')
                        expect(b).to_contain_text('Decisão registrada: Aprovada')
                        expect(autor.get_by_text('1 campo alterado',exact=False)).to_be_visible()
                        assert '&lt;fictício&gt;' in autor.content()
                        capturar(autor,'17-contexto-das-revisoes',inteira=False)
                        autor.goto(url+'?revisao_a=2&revisao_b=3')
                        expect(autor.get_by_text('0 campos alterados',exact=False)).to_be_visible()
                        expect(autor.get_by_role('region',name='Contexto da revisão B',exact=True)).to_contain_text('Não há decisão registrada')
                        autor.goto(url+'?revisao_a=3&revisao_b=2')
                        expect(autor.get_by_role('region',name='Contexto da revisão A',exact=True)).to_contain_text('Retirada')
                        assert retrato(banco) == antes
                        contexto,_=distribuir_mudanca(contexto.pk,usuarios['admin'],dict(versao_atual=contexto.versao,
                            equipe=destino,responsavel=usuarios['destino'],motivo='Transferência para conferir sigilo'))
                        antes = retrato(banco)
                        assert autor_ctx.request.get(url).status == 404
                        destino_page.goto(url+'?revisao_a=1&revisao_b=2')
                        expect(destino_page.get_by_text('Referência indisponível').first).to_be_visible()
                        assert prb.titulo not in destino_page.content() and retrato(banco) == antes
                        consulta_relatos['contexto'] = True
                    with etapa('MUD-22', 'Janela temporal na fila, fronteiras, paginação e CSV sem alterar contrato'):
                        janelas=[]
                        for n in range(21):
                            item=nova(f'V124 janela {n:02}')
                            for nome,ator in (('submeter','autor'),('aprovar','coord')):
                                item=transicionar_mudanca(item.pk,usuarios[ator],dict(versao_atual=item.versao,
                                    acao=nome,motivo='Janela fictícia da fila'))
                            janelas.append(item)
                        nova('V124 janela rascunho')
                        fila_url=base+reverse('listar_mudancas')+'?q=V124%20janela&estado=aprovada'
                        antes = retrato(banco)
                        for instante,codigo in ((inicio-timedelta(microseconds=1),'futura'),(inicio,'aberta'),
                                (janelas[0].janela_fim,'encerrada')):
                            with patch('helpdesk.views_mudancas.timezone.now',return_value=instante):
                                admin.goto(fila_url)
                            expect(admin.locator(f'[data-janela="{codigo}"]')).to_have_count(20)
                        with patch('helpdesk.views_mudancas.timezone.now',return_value=inicio):
                            admin.goto(fila_url)
                            expect(admin.get_by_text('Janela aberta não significa autorização ou prontidão completa.',exact=False)).to_be_visible()
                            capturar(admin,'18-fila-janela-aberta',inteira=False)
                            admin.get_by_role('link',name='Próxima',exact=True).click()
                            expect(admin.locator('[data-janela="aberta"]')).to_have_count(1)
                            with admin.expect_download() as download:
                                admin.get_by_role('link',name='Exportar CSV',exact=True).click()
                            arquivo=saida/'18-fila-janelas.csv'
                            download.value.save_as(str(arquivo))
                        linhas=list(csv.reader(io.StringIO(arquivo.read_text(encoding='utf-8-sig')),delimiter=';'))
                        assert arquivo.read_bytes().startswith(b'\xef\xbb\xbf')
                        assert len(linhas)==22 and all(len(l)==10 for l in linhas)
                        assert linhas[0][-1]=='Autorização vigente' and retrato(banco)==antes
                        consulta_relatos['janela'] = True
                        assert not erros_js, erros_js
                    with etapa('MUD-23', 'Conflito preservado, resumo/foco, consulta separada e reaplicação manual com e sem JavaScript'):
                        conflito = nova('V125: planejamento em duas abas')
                        editar_url = base+reverse('editar_mudanca',args=[conflito.pk])
                        autor.goto(editar_url)
                        expect(autor.locator('[data-retomar-planejamento]')).to_have_count(0)
                        versao_antiga = autor.locator('#id_versao_atual').input_value()
                        rascunho = '<b>Rascunho longo fictício</b>\n'+('Texto para reaplicar conscientemente.\n'*25)
                        autor.locator('#id_objetivo').fill(rascunho)
                        autor.locator('#id_janela_inicio').evaluate("el => el.type = 'text'")
                        autor.locator('#id_janela_inicio').fill('data-invalida')
                        antes, assinatura = retrato(banco), dados.assinatura(banco)
                        with autor.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/editar/')) as resposta:
                            autor.get_by_role('button',name='Salvar planejamento',exact=True).click()
                        assert resposta.value.status == 400
                        expect(autor.locator('#erros-planejamento-mud')).to_be_focused()
                        expect(autor.locator('#erros-planejamento-mud')).to_be_in_viewport()
                        erro_data = autor.locator('#erros-planejamento-mud a[href="#id_janela_inicio"]')
                        erro_data.focus(); erro_data.press('Enter')
                        expect(autor.locator('#id_janela_inicio')).to_be_focused()
                        assert retrato(banco)==antes and dados.assinatura(banco)==assinatura
                        segunda = autor_ctx.new_page()
                        segunda.goto(editar_url)
                        segunda.locator('#id_titulo').fill('V125: versão salva por outra aba')
                        segunda.get_by_role('button',name='Salvar planejamento',exact=True).click()
                        expect(segunda.get_by_role('heading',name='Plano de trabalho',exact=True)).to_be_visible()
                        conflito.refresh_from_db()
                        antes, assinatura = retrato(banco), dados.assinatura(banco)
                        with autor.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/editar/')) as resposta:
                            autor.get_by_role('button',name='Salvar planejamento',exact=True).click()
                        assert resposta.value.status == 409
                        expect(autor.locator('#erros-planejamento-mud')).to_be_focused()
                        expect(autor.locator('#id_objetivo')).to_have_value(rascunho)
                        expect(autor.locator('#id_janela_inicio')).to_have_value('data-invalida')
                        expect(autor.locator('#id_versao_atual')).to_have_value(versao_antiga)
                        autor.locator('#versao-salva-planejamento summary').click()
                        painel = autor.locator('#versao-salva-planejamento')
                        expect(painel).to_contain_text('V125: versão salva por outra aba')
                        assert rascunho not in painel.inner_text()
                        assert retrato(banco)==antes and dados.assinatura(banco)==assinatura
                        autor.set_viewport_size({'width':1366,'height':900})
                        autor.locator('#erros-planejamento-mud').scroll_into_view_if_needed()
                        capturar(autor,'19-conflito-planejamento-desktop',inteira=False)
                        autor.set_viewport_size({'width':390,'height':844})
                        assert autor.evaluate('document.documentElement.scrollWidth <= innerWidth')
                        capturar(autor,'20-conflito-planejamento-celular',inteira=False)
                        autor.set_viewport_size({'width':1440,'height':1000})
                        with autor.expect_popup() as aberto:
                            painel.get_by_role('link',name='Abrir formulário novo para reaplicar (abre em outra aba)',exact=True).click()
                        novo = aberto.value
                        novo.wait_for_load_state()
                        expect(novo.locator('#id_versao_atual')).to_have_value(str(conflito.versao))
                        novo.locator('#id_titulo').fill('V125: reaplicação manual')
                        conflito,_=editar_mudanca(conflito.pk,usuarios['autor'],dict(
                            versao_atual=conflito.versao,impacto='Outra disputa legítima'))
                        antes = retrato(banco)
                        with novo.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/editar/')) as resposta:
                            novo.get_by_role('button',name='Salvar planejamento',exact=True).click()
                        assert resposta.value.status==409 and retrato(banco)==antes
                        novo.goto(editar_url)
                        novo.locator('#id_titulo').fill('V125: reaplicação manual')
                        novo.get_by_role('button',name='Salvar planejamento',exact=True).click()
                        expect(novo.get_by_role('heading',name='Plano de trabalho',exact=True)).to_be_visible()
                        conflito.refresh_from_db()
                        assert conflito.titulo=='V125: reaplicação manual'
                        expect(autor.locator('#id_objetivo')).to_have_value(rascunho)
                        expect(autor.locator('#id_versao_atual')).to_have_value(versao_antiga)
                        sem_js_ctx = browser.new_context(storage_state=autor_ctx.storage_state(),java_script_enabled=False,
                            viewport={'width':390,'height':844})
                        sem_js_ctx.route('https://cdn.jsdelivr.net/**',recurso)
                        sem_js = sem_js_ctx.new_page(); sem_js.goto(editar_url)
                        conflito,_=editar_mudanca(conflito.pk,usuarios['autor'],dict(
                            versao_atual=conflito.versao,titulo='V125: conflito sem JavaScript'))
                        antes = retrato(banco)
                        with sem_js.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/editar/')) as resposta:
                            sem_js.get_by_role('button',name='Salvar planejamento',exact=True).click()
                        assert resposta.value.status==409 and sem_js.url.endswith('#erros-planejamento-mud')
                        expect(sem_js.locator('#erros-planejamento-mud')).to_be_in_viewport()
                        sem_js.locator('#versao-salva-planejamento summary').click()
                        expect(sem_js.locator('#versao-salva-planejamento')).to_contain_text('V125: conflito sem JavaScript')
                        assert retrato(banco)==antes
                        sem_js_ctx.close(); segunda.close(); novo.close()
                        orientacao_consulta['conflito']=True
                    with etapa('MUD-24', 'Expiração isolada, elegibilidade revogada e causas combinadas com revalidação do POST'):
                        diagnostico=nova('V125: causas da autorização')
                        for nome,ator in (('submeter','autor'),('aprovar','coord')):
                            diagnostico=transicionar_mudanca(diagnostico.pk,usuarios[ator],dict(
                                versao_atual=diagnostico.versao,acao=nome,motivo='Preparação do diagnóstico'))
                        antes = retrato(banco)
                        with patch('helpdesk.views_mudancas.timezone.now',return_value=diagnostico.janela_fim):
                            ver(executor,base,diagnostico)
                        item=executor.locator('[data-inicio="autorizacao"]')
                        expect(item.locator('[data-causa="janela_encerrada"]')).to_be_visible()
                        assert 'aprovador' not in item.inner_text().lower()
                        assert len(avaliar_autorizacao(diagnostico,diagnostico.janela_fim)['causas'])==1
                        assert not autorizacao_vigente(diagnostico,diagnostico.janela_fim)
                        executor.locator('#inicio-mud').evaluate("el => el.scrollIntoView({block: 'start'})")
                        capturar(executor,'21-diagnostico-expiracao',inteira=False)
                        assert retrato(banco)==antes
                        with patch('helpdesk.views_mudancas.timezone.now',return_value=diagnostico.janela_inicio-timedelta(microseconds=1)):
                            ver(executor,base,diagnostico)
                        expect(executor.get_by_text('A janela ainda não abriu.',exact=False).first).to_be_visible()
                        expect(executor.locator('[data-inicio="autorizacao"] [data-causa]')).to_have_count(0)
                        assert autorizacao_vigente(diagnostico,diagnostico.janela_inicio)
                        IntegranteEquipe.objects.filter(equipe=origem,usuario=usuarios['coord']).update(coordenador=False)
                        antes = retrato(banco)
                        with patch('helpdesk.views_mudancas.timezone.now',return_value=diagnostico.janela_inicio):
                            ver(executor,base,diagnostico)
                        expect(executor.locator('[data-causa="aprovador_elegivel"]')).to_be_visible()
                        expect(executor.locator('[data-causa="janela_encerrada"]')).to_have_count(0)
                        with patch('helpdesk.views_mudancas.timezone.now',return_value=diagnostico.janela_fim):
                            ver(executor,base,diagnostico)
                        expect(executor.locator('[data-causa="aprovador_elegivel"]')).to_be_visible()
                        expect(executor.locator('[data-causa="janela_encerrada"]')).to_be_visible()
                        assert retrato(banco)==antes
                        IntegranteEquipe.objects.filter(equipe=origem,usuario=usuarios['coord']).update(coordenador=True)
                        with patch('helpdesk.views_mudancas.timezone.now',return_value=diagnostico.janela_inicio):
                            ver(executor,base,diagnostico)
                        antes = retrato(banco)
                        with patch('helpdesk.mudancas.timezone.now',return_value=diagnostico.janela_fim):
                            assert post_acao(executor,base,diagnostico,'iniciar').status==400
                        assert retrato(banco)==antes and not ExecucaoMudanca.objects.filter(mudanca=diagnostico).exists()
                        orientacao_consulta['diagnostico']=True
                    with etapa('MUD-25', 'Recorte sem JavaScript, totais globais, mesma/inversa, indisponíveis e referências restritas'):
                        recorte=nova('V125: diferenças de revisões')
                        recorte,_=vincular_mudanca(recorte.pk,usuarios['autor'],dict(versao_atual=recorte.versao,
                            motivo='Referência da comparação'),'problema',prb.pk)
                        for nome,ator in (('submeter','autor'),('reprovar','coord'),('replanejar','autor')):
                            recorte=transicionar_mudanca(recorte.pk,usuarios[ator],dict(versao_atual=recorte.versao,
                                acao=nome,motivo='Revisão fictícia para comparar'))
                        recorte,_=editar_mudanca(recorte.pk,usuarios['autor'],dict(versao_atual=recorte.versao,
                            objetivo='Uma diferença entre catorze campos'))
                        for nome,ator in (('submeter','autor'),('aprovar','coord'),('replanejar','autor')):
                            recorte=transicionar_mudanca(recorte.pk,usuarios[ator],dict(versao_atual=recorte.versao,
                                acao=nome,motivo='Segunda decisão preservada'))
                        comparar_url=base+reverse('comparar_revisoes_mudanca',args=[recorte.pk])
                        antes = retrato(banco)
                        autor.goto(comparar_url)
                        expect(autor.locator('tr[data-campo]')).to_have_count(14)
                        autor.locator('#id_modo').select_option('diferencas')
                        autor.get_by_role('button',name='Comparar revisões',exact=True).click()
                        expect(autor.locator('tr[data-campo]')).to_have_count(1)
                        expect(autor.locator('#resumo-recorte')).to_contain_text('1 campo mostrado de 14')
                        expect(autor.get_by_role('region',name='Contexto da revisão B',exact=True)).to_contain_text('Decisão registrada: Aprovada')
                        autor.locator('#id_revisao_a').select_option('2'); autor.locator('#id_revisao_b').select_option('1')
                        autor.get_by_role('button',name='Comparar revisões',exact=True).click()
                        expect(autor.locator('tr[data-campo]')).to_have_count(1)
                        autor.locator('#id_revisao_b').select_option('2')
                        autor.get_by_role('button',name='Comparar revisões',exact=True).click()
                        expect(autor.get_by_text('Nenhuma diferença ou campo indisponível neste recorte.',exact=False)).to_be_visible()
                        assert retrato(banco)==antes
                        revisao=recorte.revisoes.get(numero=2)
                        legado=dict(revisao.plano); legado.pop('escopo')
                        RevisaoMudanca.objects.filter(pk=revisao.pk).update(plano=legado)
                        antes = retrato(banco)
                        autor.goto(comparar_url+'?revisao_a=1&revisao_b=2&modo=diferencas')
                        expect(autor.locator('tr[data-campo]')).to_have_count(2)
                        expect(autor.locator('tr[data-campo="escopo"]')).to_contain_text('Comparação indisponível')
                        autor.set_viewport_size({'width':390,'height':844})
                        assert autor.evaluate('document.documentElement.scrollWidth <= innerWidth')
                        autor.locator('#resumo-recorte').evaluate("el => el.scrollIntoView({block: 'start'})")
                        capturar(autor,'22-recorte-diferencas-celular',inteira=False)
                        autor.set_viewport_size({'width':1440,'height':1000})
                        sem_js_ctx=browser.new_context(storage_state=autor_ctx.storage_state(),java_script_enabled=False)
                        sem_js_ctx.route('https://cdn.jsdelivr.net/**',recurso)
                        sem_js=sem_js_ctx.new_page(); sem_js.goto(comparar_url+'?revisao_a=1&revisao_b=2')
                        sem_js.locator('#id_modo').select_option('diferencas')
                        sem_js.get_by_role('button',name='Comparar revisões',exact=True).click()
                        expect(sem_js.locator('tr[data-campo]')).to_have_count(2)
                        assert sem_js_ctx.request.get(comparar_url+'?modo=forjado').status==400
                        assert retrato(banco)==antes
                        sem_js_ctx.close()
                        recorte,_=distribuir_mudanca(recorte.pk,usuarios['admin'],dict(versao_atual=recorte.versao,
                            equipe=destino,responsavel=usuarios['destino'],motivo='Conferir sigilo nos dois modos'))
                        antes = retrato(banco)
                        assert autor_ctx.request.get(comparar_url).status==404
                        for modo in ('todos','diferencas'):
                            destino_page.goto(comparar_url+'?revisao_a=1&revisao_b=2&modo='+modo)
                            expect(destino_page.get_by_text('Referência indisponível').first).to_be_visible()
                            assert prb.titulo not in destino_page.content()
                        assert retrato(banco)==antes
                        orientacao_consulta['diferencas']=True
                    with etapa('MUD-26', 'Aceite explicado após passagem e reversão, inclusive sem formulário e para administrador participante'):
                        aceite=preparada('V125: aceite após passagem e reversão')
                        aceite,_=distribuir_mudanca(aceite.pk,usuarios['coord'],dict(versao_atual=aceite.versao,
                            equipe=origem,responsavel=usuarios['membro'],motivo='Passagem fictícia do executor'))
                        membro_ctx,membro_page=entrar(browser,base,'membro')
                        antes = retrato(banco)
                        ver(executor,base,aceite)
                        expect(executor.locator('#aceite-mud').locator('..')).to_contain_text('Você participou desta execução e não pode dar aceite')
                        expect(executor.locator('form[aria-label="Ação da mudança"]')).to_have_count(0)
                        ver(membro_page,base,aceite)
                        expect(membro_page.locator('#aceite-mud').locator('..')).to_contain_text('Você participou desta execução e não pode dar aceite')
                        assert retrato(banco)==antes
                        acao(coord,base,aceite,'reverter',status=302)
                        expect(coord.locator('#aceite-mud').locator('..')).to_contain_text('Você participou desta execução e não pode dar aceite')
                        expect(coord.get_by_role('link',name='Responsabilidade',exact=True)).to_be_visible()
                        coord.set_viewport_size({'width':390,'height':844})
                        coord.locator('#aceite-mud').scroll_into_view_if_needed()
                        capturar(coord,'23-aceite-coordenador-participante',inteira=False)
                        coord.set_viewport_size({'width':1440,'height':1000})
                        antes = retrato(banco)
                        assert post_acao(coord,base,aceite,'revertida',resultado_confirmado=True).status==403
                        assert retrato(banco)==antes
                        acao(admin,base,aceite,'revertida',status=302,resultado_confirmado=True,
                            relato_reversao='Configuração fictícia restaurada',validacao='Restauração verificada')
                        expect(admin.locator('#aceite-mud').locator('..')).to_contain_text('Esta mudança está encerrada')
                        admin_part=preparada('V125: administrador participante')
                        acao(admin,base,admin_part,'reverter',status=302)
                        expect(admin.locator('#aceite-mud').locator('..')).to_contain_text('Você participou desta execução e não pode dar aceite')
                        acao(coord,base,admin_part,'revertida',status=302,resultado_confirmado=True,
                            relato_reversao='Contingência fictícia aplicada',validacao='Validação independente')
                        expect(coord.locator('#aceite-mud').locator('..')).to_contain_text('Esta mudança está encerrada')
                        membro_ctx.close()
                        orientacao_consulta['aceite']=True
                        assert not erros_js, erros_js
                    with etapa('MUD-27', 'Transferência confirma na fila sem ampliar acesso; administrador mantém detalhe, teclado e sem JavaScript'):
                        for sem_javascript in (False, True):
                            transferida = nova('V126: transferência '+str(sem_javascript))
                            transferida, _ = vincular_mudanca(transferida.pk, usuarios['autor'], dict(
                                versao_atual=transferida.versao, motivo='Referência de origem fictícia'), 'problema', prb.pk)
                            ctx, pagina = entrar(browser, base, 'coord', java_script_enabled=not sem_javascript)
                            pagina.set_viewport_size({'width':390,'height':844})
                            pagina.goto(base+reverse('distribuir_mudanca', args=[transferida.pk]))
                            pagina.locator('#id_mud_distribuir_motivo').fill('Transferência fictícia por teclado')
                            pagina.locator('#id_mud_distribuir_equipe').select_option(str(destino.pk))
                            pagina.get_by_role('button', name='Carregar executores', exact=True).click()
                            expect(pagina.locator('#id_mud_distribuir_motivo')).to_have_value('Transferência fictícia por teclado')
                            pagina.locator('#id_mud_distribuir_responsavel').select_option(str(usuarios['destino'].pk))
                            quantidade, versao = transferida.eventos.count(), transferida.versao
                            pagina.get_by_role('button', name='Salvar responsabilidade', exact=True).focus()
                            pagina.keyboard.press('Enter')
                            expect(pagina).to_have_url(base+reverse('listar_mudancas'))
                            expect(pagina.get_by_text('Responsabilidade registrada.',exact=True)).to_be_visible()
                            expect(pagina.get_by_role('row').filter(has_text=transferida.titulo)).to_have_count(0)
                            transferida.refresh_from_db()
                            assert (transferida.versao,transferida.eventos.count()) == (versao+1,quantidade+1)
                            antes = estado_mudancas()
                            if sem_javascript:
                                pagina.get_by_text('Responsabilidade registrada.',exact=True).scroll_into_view_if_needed()
                                capturar(pagina,'24-transferencia-confirmada-celular',inteira=False)
                            pagina.reload()
                            assert estado_mudancas() == antes
                            assert ver(pagina,base,transferida).status == 404
                            assert ver(destino_page,base,transferida).status == 200
                            assert prb.titulo not in destino_page.locator('main').inner_text()
                            ctx.close()
                        mantida = nova('V126: administrador conserva acesso')
                        ver(admin,base,mantida)
                        admin.get_by_role('link',name='Responsabilidade',exact=True).click()
                        admin.locator('#id_mud_distribuir_equipe').select_option(str(destino.pk))
                        admin.get_by_role('button',name='Carregar executores',exact=True).click()
                        admin.locator('#id_mud_distribuir_responsavel').select_option(str(usuarios['destino'].pk))
                        admin.locator('#id_mud_distribuir_motivo').fill('Transferência administrativa fictícia')
                        admin.get_by_role('button',name='Salvar responsabilidade',exact=True).click()
                        expect(admin.get_by_role('heading',name='Plano de trabalho',exact=True)).to_be_visible()
                        navegacao_planejamento['transferencia'] = True
                    with etapa('MUD-28', 'Parecer atual, orientação por permissão e retorno explícito com teclado e sem JavaScript'):
                        membro_ctx,membro = entrar(browser,base,'membro')
                        for sem_javascript in (False,True):
                            retomada=nova('V126: retomada '+str(sem_javascript))
                            retomada=transicionar_mudanca(retomada.pk,usuarios['autor'],dict(versao_atual=retomada.versao,
                                acao='submeter',motivo='Plano fictício a revisar'))
                            retomada=transicionar_mudanca(retomada.pk,usuarios['coord'],dict(versao_atual=retomada.versao,
                                acao='reprovar',motivo='<b>Parecer V126 da revisão atual</b>'))
                            revisao = retomada.revisao_atual_id
                            ctx,pagina=entrar(browser,base,'autor',java_script_enabled=not sem_javascript)
                            pagina.set_viewport_size({'width':390,'height':844})
                            antes=estado_mudancas()
                            ver(pagina,base,retomada)
                            bloco=pagina.locator('#retomada-mud').locator('..')
                            expect(bloco).to_contain_text('<b>Parecer V126 da revisão atual</b>')
                            expect(bloco.locator('b')).to_have_count(0)
                            ver(membro,base,retomada)
                            expect(membro.locator('#retomada-mud').locator('..')).to_contain_text('não registrar o retorno')
                            expect(membro.get_by_role('link',name='Ir à ação Retornar ao planejamento')).to_have_count(0)
                            pagina.locator('#id_mud_transicao_acao').select_option('cancelar')
                            pagina.locator('#id_mud_transicao_motivo').fill('Motivo já preenchido e preservado')
                            bloco.get_by_role('link',name='Ir à ação Retornar ao planejamento').focus()
                            pagina.keyboard.press('Enter')
                            expect(pagina.locator('#id_mud_transicao_acao')).to_be_focused()
                            expect(pagina.locator('#id_mud_transicao_acao')).to_have_value('cancelar')
                            expect(pagina.locator('#id_mud_transicao_motivo')).to_have_value('Motivo já preenchido e preservado')
                            assert estado_mudancas() == antes
                            if sem_javascript:
                                bloco.scroll_into_view_if_needed()
                                capturar(pagina,'25-retomada-sem-javascript-celular',inteira=False)
                            pagina.locator('#id_mud_transicao_acao').select_option('replanejar')
                            pagina.get_by_role('button',name='Preparar ação',exact=True).click()
                            expect(pagina.locator('#id_mud_transicao_motivo')).to_have_value('Motivo já preenchido e preservado')
                            assert estado_mudancas() == antes
                            pagina.get_by_role('button',name='Registrar ação',exact=True).click()
                            expect(pagina.locator('#retomada-mud')).to_have_count(0)
                            retomada.refresh_from_db()
                            assert retomada.estado=='planejamento'
                            assert DecisaoMudanca.objects.get(revisao_id=revisao).parecer=='<b>Parecer V126 da revisão atual</b>'
                            ctx.close()
                        membro_ctx.close()
                        navegacao_planejamento['retomada']=True
                    with etapa('MUD-29', 'Filtro temporal SQL antes da página, CSV completo, estados incompatíveis e uso sem JavaScript'):
                        instante = timezone.now()
                        def aprovada_filtro(titulo):
                            item = nova(titulo)
                            for ac,ator in (('submeter','autor'),('aprovar','coord')):
                                item=transicionar_mudanca(item.pk,usuarios[ator],dict(versao_atual=item.versao,acao=ac,motivo='Massa temporal isolada'))
                            return item
                        for i in range(22):
                            aprovada_filtro('=V126-JANELA futura '+str(i))
                        for codigo,ini,fim in (('aberta',instante-timedelta(hours=1),instante+timedelta(hours=1)),
                                ('encerrada',instante-timedelta(hours=2),instante-timedelta(hours=1)),('indisponivel',None,None)):
                            item=aprovada_filtro('V126-JANELA '+codigo)
                            # Fixtures próprias, representáveis pelas constraints; não simulam autorização vigente.
                            Mudanca.objects.filter(pk=item.pk).update(janela_inicio=ini,janela_fim=fim)
                        nova('V126-JANELA planejamento')
                        ctx,pagina=entrar(browser,base,'admin',java_script_enabled=False)
                        pagina.set_viewport_size({'width':390,'height':844})
                        antes=estado_mudancas()
                        pagina.goto(base+reverse('listar_mudancas')+'?q=V126-JANELA&janela=futura')
                        expect(pagina.locator('tbody tr')).to_have_count(20)
                        expect(pagina.get_by_role('link',name='Próxima',exact=True)).to_have_attribute('href',re.compile('janela=futura'))
                        pagina.get_by_role('link',name='Próxima',exact=True).click()
                        expect(pagina.locator('tbody tr')).to_have_count(2)
                        with pagina.expect_download() as baixado:
                            pagina.get_by_role('link',name='Exportar CSV',exact=True).click()
                        conteudo=Path(baixado.value.path()).read_bytes()
                        assert conteudo.startswith(b'\xef\xbb\xbf')
                        linhas=list(csv.reader(io.StringIO(conteudo.decode('utf-8-sig')),delimiter=';'))
                        assert len(linhas)==23 and all(len(linha)==10 for linha in linhas)
                        assert all(linha[1].startswith('\t=') for linha in linhas[1:])
                        for codigo in ('aberta','encerrada','indisponivel'):
                            pagina.locator('#id_janela').select_option(codigo)
                            pagina.get_by_role('button',name='Aplicar filtros',exact=True).focus()
                            pagina.keyboard.press('Enter')
                            expect(pagina.locator('tbody tr')).to_have_count(1)
                            expect(pagina.locator('[data-janela]')).to_have_attribute('data-janela',codigo)
                        pagina.locator('#id_janela').scroll_into_view_if_needed()
                        capturar(pagina,'26-filtro-janela-celular',inteira=False)
                        pagina.goto(base+reverse('listar_mudancas')+'?q=V126-JANELA&janela=aberta&estado=planejamento')
                        expect(pagina.locator('tbody')).to_contain_text('Nenhuma mudança encontrada')
                        for sufixo in ('?janela=forjada','?janela=futura&janela=aberta'):
                            assert ctx.request.get(base+reverse('listar_mudancas')+sufixo).status==400
                            assert ctx.request.get(base+reverse('exportar_mudancas')+sufixo).status==400
                        pagina.get_by_role('link',name='Limpar',exact=True).click()
                        expect(pagina.locator('#id_janela')).to_have_value('')
                        expect(pagina.locator('#id_q')).to_have_value('')
                        assert estado_mudancas()==antes
                        ctx.close()
                        navegacao_planejamento['janela']=True
                    with etapa('MUD-30', 'Resumo do conflito compara valores autorizados, inválidos e zero diferenças sem renovar versão'):
                        for sem_javascript in (False,True):
                            rasc = nova('V126: conflito '+str(sem_javascript))
                            rasc,_=editar_mudanca(rasc.pk,usuarios['autor'],dict(versao_atual=rasc.versao,
                                janela_inicio=inicio.replace(second=0,microsecond=0),janela_fim=(inicio+timedelta(hours=1)).replace(second=0,microsecond=0)))
                            ctx,pagina=entrar(browser,base,'autor',java_script_enabled=not sem_javascript)
                            editar_url=base+reverse('editar_mudanca',args=[rasc.pk])
                            pagina.goto(editar_url)
                            versao=pagina.locator('#id_versao_atual').input_value()
                            texto='  Árvore <b>local</b>\nEspaços e linhas preservados  '
                            pagina.locator('#id_objetivo').fill(texto)
                            pagina.locator('#id_janela_inicio').evaluate("el => el.type='text'")
                            pagina.locator('#id_janela_inicio').fill('data-inválida')
                            segunda=ctx.new_page(); segunda.goto(editar_url)
                            segunda.locator('#id_titulo').fill('V126: título salvo por outra aba')
                            segunda.get_by_role('button',name='Salvar planejamento',exact=True).click()
                            expect(segunda.get_by_role('heading',name='Plano de trabalho',exact=True)).to_be_visible()
                            antes=estado_mudancas()
                            with pagina.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/editar/')) as resposta:
                                pagina.get_by_role('button',name='Salvar planejamento',exact=True).click()
                            assert resposta.value.status==409
                            expect(pagina.locator('#id_objetivo')).to_have_value(texto)
                            expect(pagina.locator('#id_versao_atual')).to_have_value(versao)
                            painel=pagina.locator('#comparacao-rascunho-mud')
                            expect(painel.locator('[data-campo="titulo"]')).to_have_attribute('data-comparacao','diferente')
                            expect(painel.locator('[data-campo="objetivo"]')).to_have_attribute('data-comparacao','diferente')
                            expect(painel.locator('[data-campo="objetivo"] b')).to_have_count(0)
                            expect(painel.locator('[data-campo="janela_inicio"]')).to_have_attribute('data-comparacao','indisponivel')
                            for largura,altura,nome in ((1366,900,'27-comparacao-rascunho-desktop'),(390,844,'28-comparacao-rascunho-celular')):
                                pagina.set_viewport_size({'width':largura,'height':altura})
                                painel.scroll_into_view_if_needed()
                                assert pagina.evaluate('document.documentElement.scrollWidth <= innerWidth')
                                if not sem_javascript:
                                    capturar(pagina,nome,inteira=False)
                            painel.locator('a[href="#id_objetivo"]').focus()
                            pagina.keyboard.press('Enter')
                            expect(pagina.locator('#id_objetivo')).to_be_focused()
                            assert estado_mudancas()==antes
                            pagina.goto(editar_url)
                            versao=pagina.locator('#id_versao_atual').input_value()
                            rasc.refresh_from_db()
                            impacto_original=rasc.impacto
                            for valor in ('Alteração intermediária fictícia',impacto_original):
                                rasc,_=editar_mudanca(rasc.pk,usuarios['autor'],dict(versao_atual=rasc.versao,impacto=valor))
                            antes=estado_mudancas()
                            with pagina.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/editar/')) as resposta:
                                pagina.get_by_role('button',name='Salvar planejamento',exact=True).click()
                            assert resposta.value.status==409
                            expect(pagina.locator('#comparacao-rascunho-mud')).to_contain_text('Não há diferenças nos campos comparados')
                            expect(pagina.locator('#id_versao_atual')).to_have_value(versao)
                            assert estado_mudancas()==antes
                            ctx.close()
                        navegacao_planejamento['rascunho']=True
                        assert not erros_js,erros_js
                except Exception:
                    for i, ctx in enumerate(browser.contexts):
                        for j, page in enumerate(ctx.pages):
                            if not page.is_closed():
                                capturar(page, f'falha-{i}-{j}')
                    raise
                finally:
                    browser.close()
                    # Fechar também enquanto o contexto assíncrono do Playwright
                    # ainda está ativo: no Windows ele pode manter outro SQLite aberto.
                    connections.close_all()
            with etapa('MUD-10', 'Recuperação de todas as tabelas, revisões e anexos com edição isolada e hashes'):
                esperado, assinatura = retrato(banco), dados.assinatura(banco)
                restaurado, media_restaurada = dados.recuperar(Path(temp))
                assert retrato(restaurado) == esperado
                arquivos = lambda raiz: {p.relative_to(raiz).as_posix(): digest(p) for p in raiz.rglob('*') if p.is_file()}
                assert arquivos(midia) == arquivos(media_restaurada) and arquivos(midia)
                with servir(restaurado, media_restaurada) as base, sync_playwright() as playwright:
                    browser = playwright.chromium.launch(headless=True)
                    try:
                        ctx, page = entrar(browser, base, 'autor')
                        ver(page, base, m)
                        expect(page.get_by_role('heading', name='Revisões e decisões preservadas')).to_be_visible()
                        assert page.locator('summary').filter(has_text=re.compile('^Revisão [1-4] ·')).count() == 4
                        assert ctx.request.get(base+reverse('baixar_anexo', args=[ticket.pk])).body() == imagem.getvalue()
                        ver(page, base, recuperavel)
                        page.get_by_role('link', name='Editar planejamento', exact=True).click()
                        page.locator('#id_titulo').fill('Mudança exclusiva da cópia recuperada')
                        page.get_by_role('button', name='Salvar planejamento', exact=True).click()
                        expect(page.get_by_role('heading', name=re.compile('Mudança exclusiva da cópia recuperada'))).to_be_visible()
                        assert ler(restaurado, f'SELECT titulo FROM helpdesk_mudanca WHERE id={recuperavel.pk}')[0]['titulo'] == 'Mudança exclusiva da cópia recuperada'
                        assert retrato(banco) == esperado and dados.assinatura(banco) == assinatura
                        cliente_restaurado, _ = entrar(browser, base, 'cliente')
                        assert cliente_restaurado.request.get(page.url).status == 404
                        capturar(page, '07-mudanca-recuperada')
                        assert not erros_js, erros_js
                    finally:
                        browser.close()
                        connections.close_all()
        assert not Path(temp).exists()
        if args.postgresql:
            assert dados.informacoes['bancos_temporarios_criados'] == dados.informacoes['bancos_temporarios_removidos'] == 2
        assert len(resultados) == 30 and {r['codigo'] for r in resultados} == {f'MUD-{n:02}' for n in range(1, 31)}
        assert all(preparacao_revisao.values())
        assert all(execucao_revisoes.values())
        assert all(consulta_relatos.values())
        assert all(type(v) is bool and v for v in orientacao_consulta.values())
        assert all(type(v) is bool and v for v in navegacao_planejamento.values())
        assert all(r['resultado'] == 'aprovado' for r in resultados)
        concluido = True
    finally:
        relatorio = {'status': 'aprovado' if concluido else 'falhou', 'versao': (ROOT/'VERSION').read_text().strip(),
            'commit': commit, 'executado_em': datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(),
            'ambiente': dados.informacoes if dados else {'backend': 'postgresql' if args.postgresql else 'sqlite'},
            'dados': 'Fictícios e independentes dos dois outros roteiros e da instalação do operador.',
            'resultados': resultados, 'capturas': capturas,
            'rascunho_sem_executor': rascunho_sem_executor,
            'preparacao_revisao': preparacao_revisao,
            'execucao_revisoes': execucao_revisoes,
            'consulta_relatos': consulta_relatos,
            'orientacao_consulta': orientacao_consulta,
            'navegacao_planejamento': navegacao_planejamento,
            'limites': ['Relatos textuais e relógio controlado; nenhuma intervenção física em infraestrutura.',
                'Sem SMTP/OAuth externos, carga ou políticas de aprovação múltipla.']}
        (saida/'resultados.json').write_text(json.dumps(relatorio, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print('PASS: 30 cenários de Gestão de Mudanças no Chromium, incluindo restauração isolada.', flush=True)


if __name__ == '__main__':
    main()
