"""Oito cenários reais de PRBs, com massa e recuperação próprias e efêmeras."""
from contextlib import contextmanager
from datetime import datetime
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
from urllib.request import urlopen
from wsgiref.simple_server import make_server
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
TITULO = 'Homologação PRB: instabilidade recorrente da rede'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--postgresql', action='store_true')
    args = parser.parse_args()
    saida = ROOT/'artifacts'/('homologacao-postgresql' if args.postgresql else 'homologacao-funcional')/'prbs'
    saida.mkdir(parents=True, exist_ok=True)
    from scripts.banco_homologacao import ambiente_temporario
    from scripts.validar_fluxo_atendimento import Silencioso
    from playwright.sync_api import sync_playwright, expect
    resultados, capturas, erros_js = [], [], []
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

    def capturar(page, nome, *, completa=True):
        conteudo = page.screenshot(path=str(saida/(nome+'.png')), full_page=completa, animations='disabled')
        capturas.append({'arquivo': nome+'.png', 'sha256': hashlib.sha256(conteudo).hexdigest()})

    try:
        with TemporaryDirectory(prefix='nexaltri-prbs-') as temp, ambiente_temporario(Path(temp), args.postgresql) as dados:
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
            from helpdesk.backups import digest
            from helpdesk.models import Equipe, IntegranteEquipe, LocalAtivo, Ativo, Chamado
            from PIL import Image
            call_command('migrate', interactive=False, verbosity=0)
            senha = secrets.token_urlsafe(24)
            usuarios = {}
            for nome, staff, admin in (('admin', True, True), ('tecnico', True, False), ('coordenador', True, False),
                    ('membro', True, False), ('destino', True, False), ('solicitante', False, False)):
                usuarios[nome] = User.objects.create_user('prb.homol.'+nome, password=senha,
                    first_name='Homologação', last_name=nome, is_staff=staff, is_superuser=admin)
            origem = Equipe.objects.create(nome='PRB — Atendimento')
            destino = Equipe.objects.create(nome='PRB — Infraestrutura')
            for nome in ('tecnico', 'coordenador', 'membro'):
                IntegranteEquipe.objects.create(equipe=origem, usuario=usuarios[nome], coordenador=nome == 'coordenador')
            IntegranteEquipe.objects.create(equipe=destino, usuario=usuarios['destino'], coordenador=True)
            local = LocalAtivo.objects.create(nome='Sala fictícia PRB')
            ativos = [Ativo.objects.create(patrimonio=f'PRB-HF-{i}', nome=f'Equipamento de rede fictício {i}',
                tipo='rede', local=local, equipe=origem, responsavel=usuarios['solicitante'], numero_serie='SERIE-PRB-PRIVADA') for i in (1, 2)]
            ativo_alheio = Ativo.objects.create(patrimonio='PRB-OUTRA-EQUIPE', nome='Ativo de outra equipe', local=local, equipe=destino)
            chamados = [Chamado.objects.create(titulo=f'Atendimento individual da rede {i}', descricao='Dados fictícios.',
                solicitante=usuarios['solicitante'], tecnico=usuarios['tecnico'], equipe=origem) for i in (1, 2)]
            imagem = io.BytesIO(); Image.new('RGB', (32, 32), '#14b8a6').save(imagem, 'PNG')
            chamados[0].anexo.save('evidencia-prb.png', ContentFile(imagem.getvalue()))
            banco, midia = dados.origem, dados.midia
            ler, retrato = dados.ler, dados.retrato
            chamados_antes = ler(banco, 'SELECT * FROM helpdesk_chamado ORDER BY id')
            avisos_antes = ler(banco, 'SELECT * FROM helpdesk_notificacao ORDER BY id')
            connections.close_all()
            cdn = {}

            @contextmanager
            def servir(db_path, media_path):
                connections.close_all()
                settings.DATABASES['default']['NAME'] = db_path
                connections['default'].settings_dict['NAME'] = db_path
                with override_settings(MEDIA_ROOT=media_path):
                    servidor = make_server('127.0.0.1', 0, StaticFilesHandler(get_wsgi_application()), handler_class=Silencioso)
                    thread = Thread(target=servidor.serve_forever, daemon=True); thread.start()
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

            def entrar(browser, base, nome):
                contexto = browser.new_context(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce')
                contexto.route('https://cdn.jsdelivr.net/**', recurso)
                page = contexto.new_page()
                page.on('pageerror', lambda erro: erros_js.append(str(erro)))
                page.goto(base+reverse('login'))
                page.locator('#floatingInput').fill(usuarios[nome].username)
                page.locator('#floatingPassword').fill(senha)
                page.get_by_role('button', name=re.compile('ENTRAR')).click()
                page.wait_for_url(lambda url: '/contas/login/' not in url)
                return contexto, page

            def cadastrar(page, base, titulo):
                page.goto(base+reverse('criar_problema')+f'?equipe={origem.pk}')
                for campo, valor in {'titulo': titulo, 'descricao': 'Recorrência fictícia em duas estações.',
                        'sintoma': 'Perda repetida de conexão.', 'impacto': 'Duas estações fictícias.'}.items():
                    page.locator('#id_'+campo).fill(valor)
                page.locator('#id_responsavel').select_option(str(usuarios['tecnico'].pk))
                page.get_by_role('button', name='Salvar problema', exact=True).click()
                expect(page.get_by_role('heading', name=re.compile(re.escape(titulo)))).to_be_visible()
                return int(re.search(r'/problemas/(\d+)/', page.url).group(1))

            def transicao(page, destino_estado, motivo):
                page.locator('#id_prb_transicao_destino').select_option(destino_estado)
                page.locator('#id_prb_transicao_motivo').fill(motivo)
                page.get_by_role('button', name='Registrar situação', exact=True).click()
                expect(page.get_by_role('heading', name='Contexto do problema', exact=True)).to_be_visible()

            def investigar(page, numero, confirmada=True):
                page.get_by_role('link', name='Investigar', exact=True).click()
                for campo, valor in {'diagnostico': f'Diagnóstico privado PRB {numero}', 'contorno': 'Contorno temporário fictício.',
                        'causa_raiz': f'Causa comprovada PRB {numero}', 'solucao': f'Solução definitiva PRB {numero}',
                        'validacao': f'Validação real do formulário, ciclo {numero}.'}.items():
                    page.locator('#id_'+campo).fill(valor)
                page.locator('#id_causa_confirmada').set_checked(confirmada)
                page.get_by_role('button', name='Salvar investigação', exact=True).click()

            def vincular(page, tipo, alvo):
                sufixo = 'chamados' if tipo == 'chamado' else 'ativos'
                page.locator(f'details:has(form[action$="/{sufixo}/"]) > summary').click()
                page.locator(f'#id_prb_vinculo_{tipo}_alvo').select_option(str(alvo))
                page.locator(f'#id_prb_vinculo_{tipo}_motivo').fill('Referência fictícia da investigação.')
                page.get_by_role('button', name='Relacionar '+tipo, exact=True).click()

            with servir(banco, midia) as base, sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                try:
                    with etapa('PRB-01', 'Cadastro próprio, acesso por equipe e recusa de solicitante e outra equipe'):
                        admin_ctx, admin = entrar(browser, base, 'admin')
                        prb_id = cadastrar(admin, base, TITULO)
                        url = reverse('detalhe_problema', args=[prb_id])
                        capturar(admin, '01-problema-desktop')
                        cliente_ctx, cliente = entrar(browser, base, 'solicitante')
                        assert cliente_ctx.request.get(base+url).status == 404
                        assert cliente_ctx.request.get(base+reverse('listar_problemas')).status == 403
                        assert cliente_ctx.request.get(base+reverse('exportar_problemas')).status == 403
                        assert cliente.get_by_role('link', name='Problemas', exact=True).count() == 0
                        destino_ctx, tecnico_destino = entrar(browser, base, 'destino')
                        assert destino_ctx.request.get(base+url).status == 404
                        tecnico_ctx, tecnico = entrar(browser, base, 'tecnico')
                        tecnico.goto(base+url)
                        expect(tecnico.get_by_role('heading', name='Contexto do problema')).to_be_visible()
                    with etapa('PRB-02', 'Dois chamados e dois ativos, sem duplicatas ou referências alheias'):
                        for ticket in chamados:
                            vincular(tecnico, 'chamado', ticket.pk)
                        for ativo in ativos:
                            vincular(tecnico, 'ativo', ativo.pk)
                        antes_eventos = len(ler(banco, 'SELECT id FROM helpdesk_eventoproblema'))
                        vincular(tecnico, 'ativo', ativos[0].pk)
                        assert len(ler(banco, 'SELECT id FROM helpdesk_eventoproblema')) == antes_eventos
                        assert len(ler(banco, 'SELECT id FROM helpdesk_vinculoproblemachamado')) == 2
                        assert len(ler(banco, 'SELECT id FROM helpdesk_vinculoproblemaativo')) == 2
                        assert tecnico.locator(f'#id_prb_vinculo_ativo_alvo option[value="{ativo_alheio.pk}"]').count() == 0
                        token = tecnico.locator('input[name=csrfmiddlewaretoken]').first.input_value()
                        versao = ler(banco, f'SELECT versao FROM helpdesk_problema WHERE id={prb_id}')[0]['versao']
                        assert tecnico_ctx.request.post(base+reverse('vincular_ativo_problema', args=[prb_id]),
                            form={'csrfmiddlewaretoken': token, 'versao_atual': versao, 'alvo': ativo_alheio.pk, 'motivo': 'Forjado'},
                            headers={'Referer': base+url}).status == 400
                    with etapa('PRB-03', 'Investigação, nota privada, hipótese, causa confirmada e contorno'):
                        transicao(tecnico, 'investigacao', 'Iniciar investigação fictícia.')
                        investigar(tecnico, 1, confirmada=False)
                        expect(tecnico.get_by_text('Hipótese / causa não confirmada', exact=True)).to_be_visible()
                        tecnico.locator('#id_prb_nota_texto').fill('Nota interna PRB: <script>window.prbInjetado=1</script>')
                        tecnico.get_by_role('button', name='Registrar nota interna', exact=True).click()
                        assert tecnico.evaluate('typeof window.prbInjetado') == 'undefined'
                        investigar(tecnico, 1)
                        expect(tecnico.get_by_text(re.compile('Erro conhecido com contorno'))).to_be_visible()
                        tecnico.set_viewport_size({'width': 390, 'height': 844})
                        assert tecnico.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                        capturar(tecnico, '02-contexto-celular', completa=False)
                        capturar(tecnico, '02-investigacao-celular')
                        tecnico.set_viewport_size({'width': 1440, 'height': 1000})
                    with etapa('PRB-04', 'Resolução validada, encerramento por coordenação e cancelamento separado'):
                        transicao(tecnico, 'resolvido', 'Causa e solução verificadas.')
                        primeiro = ler(banco, 'SELECT * FROM helpdesk_cicloproblema')[0]
                        coord_ctx, coord = entrar(browser, base, 'coordenador')
                        coord.goto(base+url); transicao(coord, 'encerrado', 'Aceite da coordenação fictícia.')
                        cancelado_id = cadastrar(admin, base, 'PRB fictício para cancelamento')
                        transicao(admin, 'cancelado', 'Duplicidade confirmada no ensaio.')
                        assert ler(banco, f'SELECT resultado, causa_confirmada FROM helpdesk_cicloproblema WHERE problema_id={cancelado_id}')[0]['resultado'] == 'cancelado'
                        assert ler(banco, 'SELECT * FROM helpdesk_chamado ORDER BY id') == chamados_antes
                        assert ler(banco, 'SELECT * FROM helpdesk_notificacao ORDER BY id') == avisos_antes
                    with etapa('PRB-05', 'Reabertura e segundo resultado preservam o ciclo anterior e seus vínculos'):
                        tecnico.goto(base+url); transicao(tecnico, 'reabrir', 'Recorrência após a primeira validação.')
                        atual = ler(banco, f'SELECT ciclo_atual, diagnostico, causa_confirmada, solucao FROM helpdesk_problema WHERE id={prb_id}')[0]
                        assert atual['ciclo_atual'] == 2 and atual['diagnostico'] == atual['solucao'] == '' and not atual['causa_confirmada']
                        vinculo_id = ler(banco, f'SELECT id FROM helpdesk_vinculoproblemaativo WHERE ativo_id={ativos[0].pk}')[0]['id']
                        seletor = f'form[action$="/ativos/{vinculo_id}/remover/"]'
                        tecnico.locator(f'details:has({seletor}) > summary').click()
                        tecnico.locator(seletor+' textarea').fill('Ativo descartado da segunda investigação.')
                        tecnico.locator(seletor).get_by_role('button', name='Confirmar remoção').click()
                        investigar(tecnico, 2)
                        transicao(tecnico, 'resolvido', 'Segunda solução validada.')
                        assert ler(banco, f'SELECT * FROM helpdesk_cicloproblema WHERE problema_id={prb_id} AND numero=1')[0] == primeiro
                        assert len(ler(banco, f'SELECT id FROM helpdesk_cicloproblema WHERE problema_id={prb_id}')) == 2
                        capturar(tecnico, '03-resultados-por-ciclo')
                    with etapa('PRB-06', 'Transferir alvos e PRB revoga acesso e redige referências em todas as apresentações'):
                        admin.goto(base+reverse('editar_ativo', args=[ativos[1].pk]))
                        admin.locator('#id_equipe').select_option(str(destino.pk))
                        admin.locator('#id_nome').fill('Nome atual restrito ao destino PRB')
                        admin.locator('#id_motivo').fill('Movimentação independente do equipamento.')
                        admin.get_by_role('button', name='Salvar ativo', exact=True).click()
                        tecnico.goto(base+url)
                        assert 'Nome atual restrito ao destino PRB' not in tecnico.content()
                        assert tecnico_ctx.request.get(base+reverse('detalhe_ativo', args=[ativos[1].pk])).status == 404
                        admin.goto(base+reverse('redistribuir_chamado', args=[chamados[0].pk])+f'?destino={destino.pk}')
                        admin.locator('#id_tecnico').select_option(str(usuarios['destino'].pk))
                        admin.locator('#id_motivo').fill('Transferência independente do atendimento.')
                        admin.get_by_role('button', name='Confirmar transferência', exact=True).click()
                        tecnico.goto(base+url)
                        assert chamados[0].titulo not in tecnico.content()
                        admin.goto(base+reverse('distribuir_problema', args=[prb_id])+f'?equipe={destino.pk}')
                        admin.locator('#id_prb_distribuir_responsavel').select_option(str(usuarios['destino'].pk))
                        admin.locator('#id_prb_distribuir_motivo').fill('Investigar na equipe de infraestrutura.')
                        admin.get_by_role('button', name='Salvar responsabilidade', exact=True).click()
                        assert tecnico_ctx.request.get(base+url).status == 404
                        tecnico_destino.goto(base+url)
                        expect(tecnico_destino.get_by_text('Referência indisponível').first).to_be_visible()
                        assert chamados[1].titulo not in tecnico_destino.content()
                        assert cliente_ctx.request.get(base+url).status == 404
                    with etapa('PRB-07', 'CSV administrativo concilia filtros, ciclo atual e restrição de acesso'):
                        assert destino_ctx.request.get(base+reverse('exportar_problemas')).status == 403
                        admin.goto(base+reverse('listar_problemas')+f'?equipe={destino.pk}&q=Homologação+PRB')
                        with admin.expect_download() as evento:
                            admin.get_by_role('link', name='Exportar CSV', exact=True).click()
                        arquivo = saida/'problemas.csv'; evento.value.save_as(arquivo)
                        linhas = list(csv.DictReader(io.StringIO(arquivo.read_text(encoding='utf-8-sig')), delimiter=';'))
                        assert len(linhas) == 1 and linhas[0]['Ciclo atual'] == '2' and linhas[0]['Equipe'] == destino.nome
                        assert linhas[0]['Solução definitiva'] == 'Solução definitiva PRB 2'
                        assert chamados[0].titulo not in arquivo.read_text(encoding='utf-8-sig')
                        capturar(admin, '04-fila-filtrada')
                        assert not erros_js, erros_js
                except Exception:
                    for i, contexto in enumerate(browser.contexts):
                        for j, page in enumerate(contexto.pages):
                            if not page.is_closed():
                                capturar(page, f'falha-{i}-{j}')
                    raise
                finally:
                    browser.close()
            with etapa('PRB-08', 'Recuperação preserva todas as tabelas, arquivos e ciclos; edição restaurada não altera origem'):
                esperado, assinatura = retrato(banco), dados.assinatura(banco)
                restaurado, media_restaurada = dados.recuperar(Path(temp))
                assert retrato(restaurado) == esperado
                arquivos = lambda raiz: {p.relative_to(raiz).as_posix(): digest(p) for p in raiz.rglob('*') if p.is_file()}
                assert arquivos(midia) == arquivos(media_restaurada) and arquivos(midia)
                with servir(restaurado, media_restaurada) as base, sync_playwright() as playwright:
                    browser = playwright.chromium.launch(headless=True)
                    try:
                        restaurado_ctx, page = entrar(browser, base, 'destino')
                        page.goto(base+url)
                        expect(page.get_by_role('heading', name='Resultados preservados por ciclo')).to_be_visible()
                        assert page.locator('summary').filter(has_text=re.compile('^Ciclo [12] ·')).count() == 2
                        assert restaurado_ctx.request.get(base+reverse('baixar_anexo', args=[chamados[0].pk])).body() == imagem.getvalue()
                        antes_notas = len(ler(restaurado, 'SELECT id FROM helpdesk_notaproblema'))
                        page.locator('#id_prb_nota_texto').fill('Nota exclusiva da cópia recuperada PRB.')
                        page.get_by_role('button', name='Registrar nota interna', exact=True).click()
                        expect(page.get_by_text('Nota exclusiva da cópia recuperada PRB.', exact=True)).to_be_visible()
                        assert len(ler(restaurado, 'SELECT id FROM helpdesk_notaproblema')) == antes_notas+1
                        assert retrato(banco) == esperado and dados.assinatura(banco) == assinatura
                        cliente_restaurado, _ = entrar(browser, base, 'solicitante')
                        assert cliente_restaurado.request.get(base+url).status == 404
                        capturar(page, '05-problema-recuperado')
                        assert not erros_js, erros_js
                    finally:
                        browser.close()
        assert not Path(temp).exists()
        if args.postgresql:
            assert dados.informacoes['bancos_temporarios_criados'] == dados.informacoes['bancos_temporarios_removidos'] == 2
        assert {r['codigo'] for r in resultados} == {f'PRB-{n:02}' for n in range(1, 9)}
        assert len(resultados) == 8 and all(r['resultado'] == 'aprovado' for r in resultados)
        concluido = True
    finally:
        relatorio = {'status': 'aprovado' if concluido else 'falhou', 'versao': (ROOT/'VERSION').read_text().strip(),
            'commit': commit, 'executado_em': datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(),
            'ambiente': dados.informacoes if dados else {'backend': 'postgresql' if args.postgresql else 'sqlite'},
            'dados': 'Fictícios, independentes dos cenários de atendimento e da instalação do operador.',
            'resultados': resultados, 'capturas': capturas,
            'limites': ['Sem SMTP/OAuth externos, carga ou colaboração entre empresas.', 'Sem anexos próprios, SLA ou aprovação de mudanças em PRBs.']}
        (saida/'resultados.json').write_text(json.dumps(relatorio, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print('PASS: 8 cenários de Problemas/PRBs no Chromium, incluindo restauração isolada.', flush=True)


if __name__ == '__main__':
    main()
