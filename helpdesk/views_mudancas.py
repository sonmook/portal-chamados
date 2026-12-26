"""Interface privada de planejamento, autorização e resultado de mudanças."""
import csv
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .ativos import ativos_acessiveis
from .estados_mudancas import PLANEJAMENTO, APROVACAO, APROVADA, REPROVADA, EM_EXECUCAO, FINAIS
from .forms_mudancas import (PlanoMudancaForm, AcaoMudancaForm, NotaMudancaForm,
    MotivoMudancaForm, DistribuicaoMudancaForm, VinculoMudancaForm, FiltrosMudancas, acoes_disponiveis,
    validar_carregamento, recusar_intencao, preparar_acao, recusar_intencao_acao, ComparacaoMudancasForm)
from .forms_problemas import _id
from .indicadores import celula_csv
from .inventario import erros_form, exigir_ti
from .models import Mudanca, RevisaoMudanca, ExecucaoMudanca, VinculoMudancaProblema, VinculoMudancaAtivo
from .mudancas import (PLANO, ACOES, ConflitoMudanca, administrador, mudancas_acessiveis,
    permissoes, avaliar_prontidao, avaliar_inicio, classificar_janela, filtrar_janela, autorizacao_vigente, orientar_aceite, referencias,
    criar_mudanca, editar_mudanca, distribuir_mudanca, transicionar_mudanca,
    registrar_nota_mudanca, vincular_mudanca)
from .problemas import problemas_acessiveis
from .views_problemas import _pagina
from .revisao_mudancas import comparar_revisoes, campos_plano_revisao, contexto_revisao
from .planejamento_mudancas import comparar_rascunho


def visivel(u, pk):
    return get_object_or_404(mudancas_acessiveis(u).select_related('equipe', 'responsavel', 'criado_por', 'revisao_atual'), pk=pk)


def selecionar(u, parametros, agora=None):
    form = FiltrosMudancas(u, parametros)
    base = mudancas_acessiveis(u).select_related('equipe', 'responsavel', 'revisao_atual')
    if not form.is_valid():
        return form, base.none()
    d = form.cleaned_data
    if d['q']:
        filtro = Q(titulo__icontains=d['q'])
        numero = _id(d['q'].removeprefix('MUD #').removeprefix('#'))
        if numero:
            filtro |= Q(pk=numero)
        base = base.filter(filtro)
    for c in ('estado', 'risco', 'equipe', 'responsavel'):
        if d[c]:
            base = base.filter(**{c: d[c]})
    if d['inicio_de']:
        base = base.filter(janela_inicio__date__gte=d['inicio_de'])
    if d['inicio_ate']:
        base = base.filter(janela_inicio__date__lte=d['inicio_ate'])
    return form, filtrar_janela(base, d['janela'], agora if agora is not None else timezone.now())


@login_required
@require_GET
@never_cache
def listar(request, *, agora=None):
    exigir_ti(request.user)
    agora = agora if agora is not None else timezone.now()
    form, base = selecionar(request.user, request.GET, agora)
    resumo = base.aggregate(total=Count('pk'), planejamento=Count('pk', filter=Q(estado__in=(PLANEJAMENTO, APROVACAO, REPROVADA))),
        aprovadas=Count('pk', filter=Q(estado=APROVADA)), execucao=Count('pk', filter=Q(estado__in=EM_EXECUCAO)),
        finais=Count('pk', filter=Q(estado__in=FINAIS)))
    parametros = request.GET.copy()
    parametros.pop('page', None)
    pagina = Paginator(base, 20).get_page(request.GET.get('page'))
    rotulos = {'futura': 'Janela futura', 'aberta': 'Janela aberta',
        'encerrada': 'Janela encerrada', 'indisponivel': 'Janela indisponível'}
    tem_janelas = bool(form.is_valid() and form.cleaned_data['janela'])
    for m in pagina:
        if m.estado == APROVADA:
            codigo = classificar_janela(m, agora)
            m.janela_fila = dict(codigo=codigo, rotulo=rotulos[codigo])
            tem_janelas = True
    return render(request, 'helpdesk/mudancas/lista.html', {'form': form, 'resumo': resumo,
        'page_obj': pagina, 'filtros': parametros.urlencode(),
        'janela_avaliada_em': agora, 'tem_janelas': tem_janelas},
        status=200 if form.is_valid() else 400)


def referencias_visiveis(u, refs):
    ids = refs.get('problemas', [])
    prbs = {p.pk: p for p in problemas_acessiveis(u).filter(pk__in=ids).only('pk', 'titulo')}
    bens = refs.get('ativos', [])
    acessiveis = set(ativos_acessiveis(u).filter(pk__in=[a['ativo_id'] for a in bens]).values_list('pk', flat=True))
    return {'problemas': [{'titulo': f'PRB #{pk} · {prbs[pk].titulo}', 'url': reverse('detalhe_problema', args=[pk])}
            if pk in prbs else {'titulo': 'Referência indisponível'} for pk in ids],
        'ativos': [{'titulo': a['patrimonio']+' · '+a['nome'],
            'url': reverse('detalhe_ativo', args=[a['ativo_id']]) if a['ativo_id'] in acessiveis else ''} for a in bens]}


def referencias_comparacao(u, refs):
    """Mesmo sigilo do detalhe, sem comparar identificadores de referências ocultas."""
    if not isinstance(refs, dict):
        return dict(problemas=[], ativos=[], indisponiveis=True)
    ids, bens = refs.get('problemas', []), refs.get('ativos', [])
    prbs = [pk for pk in ids if type(pk) is int and pk > 0] if isinstance(ids, list) else []
    ativos = [a for a in bens if isinstance(a, dict) and type(a.get('ativo_id')) is int
        and a['ativo_id'] > 0 and isinstance(a.get('patrimonio'), str) and isinstance(a.get('nome'), str)
        and len(a['patrimonio']) <= 80 and len(a['nome']) <= 150] if isinstance(bens, list) else []
    resultado = referencias_visiveis(u, dict(problemas=prbs, ativos=ativos))
    resultado['indisponiveis'] = (not isinstance(ids, list) or not isinstance(bens, list)
        or len(prbs) != len(ids) or len(ativos) != len(bens))
    return resultado


def campos_plano(valores):
    return campos_plano_revisao(valores)


def contexto(request, m):
    u = request.user
    agora = timezone.now()
    p = permissoes(u, m)
    retomada = None
    if m.estado == REPROVADA:
        revisao = RevisaoMudanca.objects.filter(pk=m.revisao_atual_id, mudanca_id=m.pk).select_related(
            'submetido_por', 'decisao__autor').first()
        retomada = contexto_revisao(revisao) if revisao else {}
        if retomada.get('decisao') and retomada['decisao']['resultado'] != 'Reprovada':
            retomada['decisao'] = None
        retomada['pode_replanejar'] = p['replanejar']
    revisoes = _pagina(request, m.revisoes.select_related('submetido_por', 'decisao__autor'), 'revisoes_page')
    for r in revisoes:
        r.campos_plano = campos_plano(r.plano)
        r.referencias_visiveis = referencias_comparacao(u, r.referencias)
    eventos = _pagina(request, m.eventos.select_related('autor'), 'eventos_page')
    for e in eventos:
        e.acao_legivel = ACOES.get(e.acao, e.acao)
        e.referencias_visiveis = referencias_visiveis(u, {'problemas': [e.problema_id] if e.problema_id else [],
            'ativos': [{'ativo_id': e.ativo_id, 'patrimonio': e.ativo_patrimonio, 'nome': e.ativo_nome}] if e.ativo_id else []})
        alteracoes = e.alteracoes if isinstance(e.alteracoes, dict) else {}
        e.situacao = alteracoes.get('estado')
        e.campos_alterados = campos_evento(e)
    vinculos_prb = _pagina(request, m.vinculos_problemas.all(), 'problemas_page')
    refs = referencias_visiveis(u, {'problemas': [v.problema_id for v in vinculos_prb]})['problemas']
    vinculos_prb.object_list = [{'pk': v.pk, 'vigente': v.vigente, 'referencia': r,
        'remover_form': MotivoMudancaForm(m, nome=f'remover_problema_{v.pk}')} for v, r in zip(vinculos_prb, refs)]
    vinculos_ativos = _pagina(request, m.vinculos_ativos.all(), 'ativos_page')
    refs = referencias_visiveis(u, {'ativos': [{'ativo_id': v.ativo_id, 'patrimonio': v.patrimonio, 'nome': v.nome} for v in vinculos_ativos]})['ativos']
    vinculos_ativos.object_list = [{'pk': v.pk, 'vigente': v.vigente, 'referencia': r,
        'remover_form': MotivoMudancaForm(m, nome=f'remover_ativo_{v.pk}')} for v, r in zip(vinculos_ativos, refs)]
    e = ExecucaoMudanca.objects.filter(mudanca=m).select_related('iniciado_por', 'finalizado_por').first()
    avisos = []
    if m.janela_fim and agora >= m.janela_fim and m.estado not in FINAIS:
        avisos.append('A janela planejada terminou. Replaneje antes de iniciar; se a execução já começou, registre os fatos e o desfecho normalmente.')
    atuais = referencias(m)
    from .models import Problema, Ativo
    if Problema.objects.filter(pk__in=atuais['problemas']).exclude(equipe_id=m.equipe_id).exists() or Ativo.objects.filter(
            pk__in=[a['ativo_id'] for a in atuais['ativos']]).filter(~Q(equipe_id=m.equipe_id) | Q(status='baixado')).exists():
        avisos.append('Uma referência mudou de equipe ou disponibilidade. Antes de iniciar, replaneje os vínculos; após o início, registre o desfecho sem ampliar o acesso ao alvo.')
    prontidao = avaliar_prontidao(m, agora=agora) if m.estado == PLANEJAMENTO else None
    inicio = avaliar_inicio(m, agora=agora) if m.estado == APROVADA else None
    if prontidao:
        for item in prontidao['pendencias']:
            item['url'] = ''
            if item['correcao'] == 'plano' and p['editar']:
                item['url'] = reverse('editar_mudanca', args=[m.pk]) + '#id_' + item['campo']
            elif item['correcao'] == 'responsabilidade' and p['distribuir']:
                item['url'] = reverse('distribuir_mudanca', args=[m.pk])
            elif item['correcao'] == 'referencias' and p['vincular']:
                item['url'] = reverse('detalhe_mudanca', args=[m.pk]) + '#referencias-mud'
    return {'mudanca': m, 'permissoes_mud': p, 'campos_plano': campos_plano({c: getattr(m, c) for c in PLANO}),
        'revisoes_mud': revisoes, 'eventos_mud': eventos, 'notas_mud': _pagina(request, m.notas.select_related('autor'), 'notas_page'),
        'problemas_mud': vinculos_prb, 'ativos_mud': vinculos_ativos, 'execucao_mud': e,
        'participantes_mud': e.participantes.select_related('usuario') if e else [], 'avisos_mud': avisos,
        'orientacao_aceite': orientar_aceite(u, m, p, e),
        'retomada_mud': retomada,
        'prontidao_mud': prontidao, 'inicio_mud': inicio,
        'acao_form': AcaoMudancaForm(u, m, prontidao=prontidao, inicio=inicio), 'tem_acoes': bool(acoes_disponiveis(u, m)),
        'nota_form': NotaMudancaForm(m, nome='nota'), 'remover_form': MotivoMudancaForm(m, nome='remover'),
        'problema_form': VinculoMudancaForm(u, m, 'problema') if p['vincular'] else None,
        'ativo_form': VinculoMudancaForm(u, m, 'ativo') if p['vincular'] else None}


def campos_evento(evento):
    if evento.acao != 'planejamento' or not isinstance(evento.alteracoes, dict):
        return []
    if set(evento.alteracoes) - {*PLANO, 'autores_plano'}:
        return []
    return [Mudanca._meta.get_field(c).verbose_name.capitalize() for c in PLANO
        if isinstance(evento.alteracoes.get(c), dict) and evento.alteracoes[c].get('alterado') is True]


@login_required
@require_GET
@never_cache
def detalhe(request, mudanca_id):
    return render(request, 'helpdesk/mudancas/detalhe.html', contexto(request, visivel(request.user, mudanca_id)))


@login_required
@require_GET
@never_cache
def comparar(request, mudanca_id):
    m = visivel(request.user, mudanca_id)
    numeros = list(m.revisoes.order_by('-numero').values_list('numero', flat=True))
    dados = request.GET.copy()
    if 'revisao_a' not in dados and 'revisao_b' not in dados and len(numeros) >= 2:
        dados.update(revisao_a=numeros[1], revisao_b=numeros[0])
    dados = dados or None
    form = ComparacaoMudancasForm(numeros, dados)
    ctx = dict(mudanca=m, form=form, tem_par=len(numeros) >= 2)
    status = 200
    if not ctx['tem_par'] and 'modo' in request.GET and request.GET['modo'] not in ('todos', 'diferencas'):
        form.is_valid()
        status = 400
    if ctx['tem_par']:
        if not form.is_valid():
            status = 400
        else:
            a, b = form.cleaned_data['revisao_a'], form.cleaned_data['revisao_b']
            revisoes = {r.numero: r for r in m.revisoes.filter(numero__in=[a, b]).select_related('submetido_por', 'decisao__autor')}
            if a not in revisoes or b not in revisoes:
                raise Http404
            ra, rb = revisoes[a], revisoes[b]
            comparacao = comparar_revisoes(ra, rb)
            modo = form.cleaned_data['modo']
            linhas = [l for l in comparacao['linhas'] if modo == 'todos' or l['situacao'] != 'igual']
            ctx.update(revisao_a=ra, revisao_b=rb, comparacao=comparacao,
                linhas_comparacao=linhas, quantidade_exibida=len(linhas), modo_comparacao=modo,
                url_comparacao_completa=reverse('comparar_revisoes_mudanca', args=[m.pk])+'?'+urlencode(
                    dict(revisao_a=a, revisao_b=b, modo='todos')),
                contexto_a=contexto_revisao(ra), contexto_b=contexto_revisao(rb),
                referencias_a=referencias_comparacao(request.user, ra.referencias),
                referencias_b=referencias_comparacao(request.user, rb.referencias))
    return render(request, 'helpdesk/mudancas/comparacao.html', ctx, status=status)


def _erro(form, erro):
    if isinstance(erro, ConflitoMudanca):
        form.add_error(None, ('A mudança foi alterada. Seu preenchimento foi preservado; consulte a versão salva abaixo e reaplique conscientemente em um formulário novo.'
            if isinstance(form, PlanoMudancaForm) else 'A mudança foi alterada. Seu preenchimento foi preservado; reabra a página para revisar a versão atual.'))
        return 409
    erros_form(form, erro)
    return 400


def _validar(form, m):
    valido = form.is_valid()
    versao = form.cleaned_data.get('versao_atual')
    if versao is not None and versao != (m.versao if m.pk else 0):
        return False, _erro(form, ConflitoMudanca())
    return valido, 400


@login_required
@require_http_methods(['GET', 'POST'])
@never_cache
def editar(request, mudanca_id=None):
    exigir_ti(request.user)
    m = visivel(request.user, mudanca_id) if mudanca_id else Mudanca()
    conflito_situacao = False
    if m.pk and not permissoes(request.user, m)['editar']:
        versao = _id(request.POST.get('versao_atual')) if request.method == 'POST' else None
        conflito_situacao = bool(m.estado != PLANEJAMENTO and versao and versao != m.versao)
        if not conflito_situacao:
            raise PermissionDenied
    form = PlanoMudancaForm(request.user, request.POST if request.method == 'POST' else None,
        instance=m, equipe_inicial=request.GET.get('equipe'))
    status = 200
    aviso = ''
    if request.method == 'POST':
        if conflito_situacao:
            form.is_valid()
            valido, status = False, _erro(form, ConflitoMudanca())
        elif request.POST.get('intencao') == 'carregar_executores' and 'equipe' in form.fields:
            aviso = validar_carregamento(form)
            status = 400 if form.errors else 200
            if form.cleaned_data.get('versao_atual') is not None and form.cleaned_data['versao_atual'] != (m.versao if m.pk else 0):
                status = _erro(form, ConflitoMudanca())
            valido = False
        elif request.POST.get('intencao') == 'salvar':
            valido, status = _validar(form, m)
        else:
            recusar_intencao(form)
            valido, status = False, 400
        if valido:
            try:
                salvo, mudou = editar_mudanca(m.pk, request.user, form.cleaned_data) if m.pk else (criar_mudanca(request.user, form.cleaned_data), True)
            except (ConflitoMudanca, ValidationError) as erro:
                status = _erro(form, erro)
            else:
                messages.success(request, 'Plano registrado com histórico.' if mudou else 'Nenhuma alteração necessária.')
                return redirect(reverse('detalhe_mudanca', args=[salvo.pk])+'#conteudo-principal')
    plano_salvo = None
    if status == 409 and m.pk:
        # Nunca usar a instância do ModelForm: _post_clean pode conter o POST antigo.
        atual = visivel(request.user, m.pk)
        plano_salvo = dict(mudanca=atual, campos=campos_plano({c: getattr(atual, c) for c in PLANO}),
            avaliado_em=timezone.now(), pode_editar=permissoes(request.user, atual)['editar'],
            comparacao=comparar_rascunho(form, atual))
        m = atual
    return render(request, 'helpdesk/mudancas/formulario.html', {'form': form, 'mudanca': m,
        'plano_salvo': plano_salvo, 'retomar_planejamento': status in (400, 409),
        'equipes_selecao': form.fields['equipe'].queryset if 'equipe' in form.fields else None,
        'equipe_selecionada': form['equipe'].value() if 'equipe' in form.fields else None,
        'aviso_carregamento': aviso, 'distribuicao': False}, status=status)


@login_required
@require_http_methods(['GET', 'POST'])
@never_cache
def distribuir(request, mudanca_id):
    m = visivel(request.user, mudanca_id)
    if not permissoes(request.user, m)['distribuir']:
        raise PermissionDenied
    form = DistribuicaoMudancaForm(m, request.POST if request.method == 'POST' else None, equipe_inicial=request.GET.get('equipe'))
    status = 200
    aviso = ''
    if request.method == 'POST':
        if request.POST.get('intencao') == 'carregar_executores':
            aviso = validar_carregamento(form)
            status = 400 if form.errors else 200
            if form.cleaned_data.get('versao_atual') is not None and form.cleaned_data['versao_atual'] != m.versao:
                status = _erro(form, ConflitoMudanca())
            valido = False
        elif request.POST.get('intencao') == 'salvar':
            valido, status = _validar(form, m)
        else:
            recusar_intencao(form)
            valido, status = False, 400
        if valido:
            try:
                salvo, mudou = distribuir_mudanca(m.pk, request.user, form.cleaned_data)
            except (ConflitoMudanca, ValidationError) as erro:
                status = _erro(form, erro)
            else:
                messages.success(request, 'Responsabilidade registrada.' if mudou else 'Nenhuma alteração necessária.')
                if not mudancas_acessiveis(request.user).filter(pk=salvo.pk).exists():
                    return redirect('listar_mudancas')
                return redirect('detalhe_mudanca', mudanca_id=salvo.pk)
    return render(request, 'helpdesk/mudancas/formulario.html', {'form': form, 'mudanca': m,
        'equipes_selecao': form.fields['equipe'].queryset, 'equipe_selecionada': form['equipe'].value(),
        'aviso_carregamento': aviso, 'distribuicao': True}, status=status)


@login_required
@require_POST
@never_cache
def agir(request, mudanca_id, acao):
    m = visivel(request.user, mudanca_id)
    if acao == 'nota':
        if not permissoes(request.user, m)['nota']:
            raise PermissionDenied
        form = NotaMudancaForm(m, request.POST, nome='nota')
    else:
        if not acoes_disponiveis(request.user, m):
            raise PermissionDenied
        form = AcaoMudancaForm(request.user, m, request.POST)
    if acao != 'nota' and request.POST.get('intencao') != 'registrar_acao':
        if request.POST.get('intencao') == 'preparar_acao':
            preparar_acao(form)
        else:
            recusar_intencao_acao(form)
        status = 400 if form.errors else 200
        if form.cleaned_data.get('versao_atual') is not None and form.cleaned_data['versao_atual'] != m.versao:
            status = _erro(form, ConflitoMudanca())
        valido = False
    else:
        valido, status = _validar(form, m)
    if valido:
        try:
            if acao == 'nota':
                registrar_nota_mudanca(m.pk, request.user, form.cleaned_data)
                mudou = True
            else:
                _, mudou = transicionar_mudanca(m.pk, request.user, form.cleaned_data, com_resultado=True)
        except (ConflitoMudanca, ValidationError) as erro:
            status = _erro(form, erro)
        else:
            if mudou:
                messages.success(request, 'Registro incluído no histórico da mudança.')
            else:
                messages.info(request, 'Nenhuma alteração necessária nos relatos.')
            # Um Location sem fragmento herdaria a âncora do POST no navegador,
            # levando o GET de sucesso ao formulário e escondendo a confirmação.
            destino = reverse('detalhe_mudanca', args=[m.pk])
            return redirect(destino + ('#conteudo-principal' if acao != 'nota' else ''))
    ctx = contexto(request, m)
    ctx['nota_form' if acao == 'nota' else 'acao_form'] = form
    ctx['retomar_acao'] = acao != 'nota'
    return render(request, 'helpdesk/mudancas/detalhe.html', ctx, status=status)


@login_required
@require_POST
@never_cache
def vincular(request, mudanca_id, tipo, vinculo_id=None):
    m = visivel(request.user, mudanca_id)
    if not permissoes(request.user, m)['vincular']:
        raise PermissionDenied
    form = MotivoMudancaForm(m, request.POST, nome=f'remover_{tipo}_{vinculo_id}') if vinculo_id else VinculoMudancaForm(request.user, m, tipo, request.POST)
    valido, status = _validar(form, m)
    if valido:
        modelo = VinculoMudancaProblema if tipo == 'problema' else VinculoMudancaAtivo
        alvo_id = getattr(get_object_or_404(modelo, pk=vinculo_id, mudanca=m), tipo+'_id') if vinculo_id else form.cleaned_data['alvo'].pk
        try:
            vincular_mudanca(m.pk, request.user, form.cleaned_data, tipo, alvo_id, remover=bool(vinculo_id))
        except (ConflitoMudanca, ValidationError) as erro:
            status = _erro(form, erro)
        else:
            messages.success(request, 'Vínculo atualizado; revisões anteriores preservadas.')
            return redirect('detalhe_mudanca', mudanca_id=m.pk)
    ctx = contexto(request, m)
    ctx['remover_form' if vinculo_id else ('problema_form' if tipo == 'problema' else 'ativo_form')] = form
    ctx['erro_vinculo'] = form.errors if vinculo_id else None
    if vinculo_id:
        for v in ctx['problemas_mud' if tipo == 'problema' else 'ativos_mud']:
            if v['pk'] == vinculo_id:
                v['remover_form'] = form
    return render(request, 'helpdesk/mudancas/detalhe.html', ctx, status=status)


@login_required
@require_GET
@never_cache
def exportar(request):
    if not administrador(request.user):
        raise PermissionDenied
    agora = timezone.now()
    form, base = selecionar(request.user, request.GET, agora)
    if not form.is_valid():
        return listar(request, agora=agora)
    resposta = HttpResponse(content_type='text/csv; charset=utf-8')
    resposta['Content-Disposition'] = 'attachment; filename="mudancas.csv"'
    resposta.write('\ufeff')
    writer = csv.writer(resposta, delimiter=';')
    writer.writerow(['Mudança', 'Título', 'Situação', 'Risco', 'Equipe', 'Executor', 'Início planejado', 'Fim planejado', 'Revisão', 'Autorização vigente'])
    for m in base.iterator():
        data = lambda d: timezone.localtime(d).isoformat() if d else ''
        valores = [m.pk, m.titulo, m.get_estado_display(), m.get_risco_display(), m.equipe.nome,
            (m.responsavel.get_full_name() or m.responsavel.username) if m.responsavel else '',
            data(m.janela_inicio), data(m.janela_fim), m.revisao_numero, 'Sim' if autorizacao_vigente(m, agora) else 'Não']
        writer.writerow([celula_csv(v) for v in valores])
    resposta['Cache-Control'] = 'private, no-store'
    return resposta
