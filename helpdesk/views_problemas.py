"""Portal privado de investigação, com apresentação autorizada das referências."""
import csv

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .acesso import chamados_com_acesso_interno
from .ativos import ativos_acessiveis, exigir_admin
from .estados_problemas import EM_TRABALHO, RESOLVIDO, TERMINAIS
from .forms_problemas import (CadastroProblemaForm, InvestigacaoProblemaForm, NotaProblemaForm,
    MotivoProblemaForm, DistribuicaoProblemaForm, TransicaoProblemaForm,
    VinculoProblemaForm, FiltrosProblemas, transicoes_disponiveis, _id)
from .indicadores import celula_csv
from .inventario import erros_form, exigir_ti
from .models import Problema, VinculoProblemaChamado, VinculoProblemaAtivo
from .problemas import (problemas_acessiveis, permissoes, ROTULOS, ACOES,
    ConflitoProblema, criar_problema, editar_problema, registrar_nota,
    distribuir_problema, transicionar_problema, vincular_problema)


def visivel(usuario, problema_id):
    return get_object_or_404(problemas_acessiveis(usuario).select_related('equipe', 'responsavel', 'criado_por'), pk=problema_id)


def selecionar(usuario, parametros):
    form = FiltrosProblemas(usuario, parametros)
    base = problemas_acessiveis(usuario).select_related('equipe', 'responsavel')
    if not form.is_valid():
        return form, base.none()
    dados = form.cleaned_data
    if dados['q']:
        filtro = Q(titulo__icontains=dados['q'])
        numero = _id(dados['q'].removeprefix('PRB #').removeprefix('#'))
        if numero:
            filtro |= Q(pk=numero)
        base = base.filter(filtro)
    for campo in ('estado', 'prioridade', 'equipe', 'responsavel'):
        if dados[campo]:
            base = base.filter(**{campo: dados[campo]})
    if dados['causa']:
        base = base.filter(causa_confirmada=dados['causa'] != 'hipotese')
        if dados['causa'] == 'conhecido':
            base = base.exclude(contorno='')
    return form, base


@login_required
@require_GET
@never_cache
def listar(request):
    exigir_ti(request.user)
    form, base = selecionar(request.user, request.GET)
    resumo = base.aggregate(total=Count('pk'), em_trabalho=Count('pk', filter=Q(estado__in=EM_TRABALHO)),
        aguardando=Count('pk', filter=Q(estado=RESOLVIDO)), terminais=Count('pk', filter=Q(estado__in=TERMINAIS)))
    parametros = request.GET.copy()
    parametros.pop('page', None)
    return render(request, 'helpdesk/problemas/lista.html', {'form': form,
        'page_obj': Paginator(base, 20).get_page(request.GET.get('page')),
        'filtros': parametros.urlencode(), 'resumo': resumo}, status=200 if form.is_valid() else 400)


def referencias_visiveis(usuario, referencias):
    ids = referencias.get('chamados', [])
    chamados = {c.pk: c for c in chamados_com_acesso_interno(usuario).filter(pk__in=ids).only('pk', 'titulo')}
    ativos = referencias.get('ativos', [])
    acessiveis = set(ativos_acessiveis(usuario).filter(pk__in=[a['ativo_id'] for a in ativos]).values_list('pk', flat=True))
    return {'chamados': [{'titulo': chamados[pk].titulo, 'numero': pk, 'url': reverse('detalhes_chamado', args=[pk])}
            if pk in chamados else {'titulo': 'Referência indisponível'} for pk in ids],
        'ativos': [{'patrimonio': a['patrimonio'], 'nome': a['nome'],
            'url': reverse('detalhe_ativo', args=[a['ativo_id']]) if a['ativo_id'] in acessiveis else ''} for a in ativos]}


def _pagina(request, registros, parametro):
    pagina = Paginator(registros, 15).get_page(request.GET.get(parametro))
    parametros = request.GET.copy()
    parametros.pop(parametro, None)
    pagina.parametro, pagina.filtros = parametro, parametros.urlencode()
    return pagina


def contexto_detalhe(request, problema):
    from .mudancas import mudancas_acessiveis
    usuario = request.user
    p = permissoes(usuario, problema)
    chamados = _pagina(request, problema.vinculos_chamados.all(), 'chamados_page')
    refs = referencias_visiveis(usuario, {'chamados': [v.chamado_id for v in chamados]})['chamados']
    chamados.object_list = [{'vinculo_id': v.pk, 'vigente': v.ativo, 'referencia': r}
        for v, r in zip(chamados, refs)]
    ativos = _pagina(request, problema.vinculos_ativos.all(), 'ativos_page')
    refs = referencias_visiveis(usuario, {'ativos': [{'ativo_id': v.ativo_id, 'patrimonio': v.patrimonio, 'nome': v.nome} for v in ativos]})['ativos']
    ativos.object_list = [{'vinculo_id': v.pk, 'vigente': v.vigente, 'referencia': r} for v, r in zip(ativos, refs)]
    eventos = _pagina(request, problema.eventos.select_related('autor'), 'eventos_page')
    for evento in eventos:
        evento.acao_legivel = ACOES.get(evento.acao, evento.acao)
        evento.campos = [ROTULOS.get(c.removesuffix('_id'), c.replace('_', ' ')) for c in evento.alteracoes]
        evento.comparacoes = [{'campo': ROTULOS.get(c.removesuffix('_id'), c), 'antes': v['antes'], 'depois': v['depois']}
            for c, v in evento.alteracoes.items() if isinstance(v, dict) and 'antes' in v and 'depois' in v]
        evento.referencias_visiveis = referencias_visiveis(usuario, {
            'chamados': [evento.chamado_id] if evento.chamado_id else [],
            'ativos': [{'ativo_id': evento.ativo_id, 'patrimonio': evento.ativo_patrimonio, 'nome': evento.ativo_nome}] if evento.ativo_id else []})
    ciclos = _pagina(request, problema.ciclos.all(), 'ciclos_page')
    for ciclo in ciclos:
        ciclo.referencias_visiveis = referencias_visiveis(usuario, ciclo.referencias)
    return {'problema': problema, 'permissoes_prb': p, 'chamados_prb': chamados, 'ativos_prb': ativos,
        'mudancas_relacionadas': mudancas_acessiveis(usuario).filter(vinculos_problemas__problema=problema).distinct().order_by('-pk')[:20],
        'notas_prb': _pagina(request, problema.notas.select_related('autor'), 'notas_page'),
        'eventos_prb': eventos, 'ciclos_prb': ciclos,
        'nota_form': NotaProblemaForm(problema, nome='nota'),
        'assumir_form': MotivoProblemaForm(problema, nome='assumir'),
        'transicao_form': TransicaoProblemaForm(usuario, problema),
        'tem_transicoes': bool(transicoes_disponiveis(usuario, problema)),
        'chamado_form': VinculoProblemaForm(usuario, problema, 'chamado') if p['vincular'] else None,
        'ativo_prb_form': VinculoProblemaForm(usuario, problema, 'ativo') if p['vincular'] else None,
        'remover_form': MotivoProblemaForm(problema, nome='remover')}


@login_required
@require_GET
@never_cache
def detalhe(request, problema_id):
    return render(request, 'helpdesk/problemas/detalhe.html', contexto_detalhe(request, visivel(request.user, problema_id)))


def _erro(form, erro):
    if isinstance(erro, ConflitoProblema):
        form.add_error(None, 'O problema foi alterado. Seu preenchimento foi preservado; reabra a página para revisar a versão atual.')
        return 409
    erros_form(form, erro)
    return 400


def validar_formulario(form, problema):
    valido = form.is_valid()
    esperado = problema.versao if problema.pk else 0
    versao = form.cleaned_data.get('versao_atual')
    if versao is not None and versao != esperado:
        return False, _erro(form, ConflitoProblema())
    return valido, 400


@login_required
@require_http_methods(['GET', 'POST'])
@never_cache
def editar(request, problema_id=None, investigacao=False):
    exigir_ti(request.user)
    problema = visivel(request.user, problema_id) if problema_id else Problema()
    if problema.pk and not permissoes(request.user, problema)['investigar' if investigacao else 'editar']:
        raise PermissionDenied
    if investigacao:
        form = InvestigacaoProblemaForm(request.POST if request.method == 'POST' else None, instance=problema)
    else:
        form = CadastroProblemaForm(request.user, request.POST if request.method == 'POST' else None,
            instance=problema, equipe_inicial=request.GET.get('equipe'))
    status = 200
    if request.method == 'POST':
        valido, status = validar_formulario(form, problema)
        if valido:
            try:
                if problema.pk:
                    salvo, mudou = editar_problema(problema.pk, request.user, form.cleaned_data, investigacao=investigacao)
                else:
                    salvo, mudou = criar_problema(request.user, form.cleaned_data), True
            except (ConflitoProblema, ValidationError) as erro:
                status = _erro(form, erro)
            else:
                messages.success(request, 'Problema registrado com histórico.' if mudou else 'Nenhuma alteração necessária.')
                return redirect('detalhe_problema', problema_id=salvo.pk)
    return render(request, 'helpdesk/problemas/formulario.html', {'form': form, 'problema': problema,
        'equipes_selecao': form.fields['equipe'].queryset if 'equipe' in form.fields else None,
        'equipe_selecionada': form['equipe'].value() if 'equipe' in form.fields else None,
        'investigacao': investigacao, 'distribuicao': False}, status=status)


@login_required
@require_http_methods(['GET', 'POST'])
@never_cache
def distribuir(request, problema_id):
    problema = visivel(request.user, problema_id)
    if not permissoes(request.user, problema)['distribuir']:
        raise PermissionDenied
    form = DistribuicaoProblemaForm(problema, request.POST if request.method == 'POST' else None, equipe_inicial=request.GET.get('equipe'))
    status = 200
    if request.method == 'POST':
        valido, status = validar_formulario(form, problema)
        if valido:
            try:
                salvo, mudou = distribuir_problema(problema.pk, request.user, form.cleaned_data)
            except (ConflitoProblema, ValidationError) as erro:
                status = _erro(form, erro)
            else:
                messages.success(request, 'Responsabilidade atualizada.' if mudou else 'Nenhuma alteração necessária.')
                if problemas_acessiveis(request.user).filter(pk=salvo.pk).exists():
                    return redirect('detalhe_problema', problema_id=salvo.pk)
                return redirect('listar_problemas')
    return render(request, 'helpdesk/problemas/formulario.html', {'form': form, 'problema': problema,
        'equipes_selecao': form.fields['equipe'].queryset, 'equipe_selecionada': form['equipe'].value(),
        'distribuicao': True, 'investigacao': False}, status=status)


@login_required
@require_POST
@never_cache
def agir(request, problema_id, acao):
    problema = visivel(request.user, problema_id)
    if acao == 'nota':
        form = NotaProblemaForm(problema, request.POST, nome='nota')
        executar, chave, permissao = registrar_nota, 'nota_form', 'nota'
    elif acao == 'assumir':
        form = MotivoProblemaForm(problema, request.POST, nome='assumir')
        executar = lambda pk, autor, dados: distribuir_problema(pk, autor, dados, assumir=True)
        chave, permissao = 'assumir_form', 'assumir'
    else:
        form = TransicaoProblemaForm(request.user, problema, request.POST)
        executar, chave, permissao = transicionar_problema, 'transicao_form', 'consultar'
    if not permissoes(request.user, problema)[permissao]:
        raise PermissionDenied
    valido, status = validar_formulario(form, problema)
    if valido:
        try:
            executar(problema.pk, request.user, form.cleaned_data)
        except (ConflitoProblema, ValidationError) as erro:
            status = _erro(form, erro)
        else:
            messages.success(request, 'Registro incluído no histórico do problema.')
            return redirect('detalhe_problema', problema_id=problema.pk)
    contexto = contexto_detalhe(request, visivel(request.user, problema_id))
    contexto[chave] = form
    return render(request, 'helpdesk/problemas/detalhe.html', contexto, status=status)


@login_required
@require_POST
@never_cache
def vincular(request, problema_id, tipo, vinculo_id=None):
    problema = visivel(request.user, problema_id)
    if not permissoes(request.user, problema)['vincular']:
        raise PermissionDenied
    if vinculo_id:
        modelo = VinculoProblemaChamado if tipo == 'chamado' else VinculoProblemaAtivo
        vinculo = get_object_or_404(modelo, pk=vinculo_id, problema=problema)
        alvo_id = vinculo.chamado_id if tipo == 'chamado' else vinculo.ativo_id
        form = MotivoProblemaForm(problema, request.POST, nome='remover')
        chave = 'remover_form'
    else:
        form = VinculoProblemaForm(request.user, problema, tipo, request.POST)
        chave = 'chamado_form' if tipo == 'chamado' else 'ativo_prb_form'
    valido, status = validar_formulario(form, problema)
    if valido:
        try:
            vincular_problema(problema.pk, request.user, form.cleaned_data, tipo,
                alvo_id if vinculo_id else form.cleaned_data['alvo'].pk, ativar=not bool(vinculo_id))
        except (ConflitoProblema, ValidationError) as erro:
            status = _erro(form, erro)
        else:
            messages.success(request, 'Vínculo atualizado; referências históricas preservadas.')
            return redirect('detalhe_problema', problema_id=problema.pk)
    contexto = contexto_detalhe(request, visivel(request.user, problema_id))
    contexto[chave] = form
    if vinculo_id:
        contexto.update(remover_tipo=tipo, remover_vinculo_id=vinculo_id)
    return render(request, 'helpdesk/problemas/detalhe.html', contexto, status=status)


@login_required
@require_GET
@never_cache
def exportar(request):
    exigir_admin(request.user)
    form, base = selecionar(request.user, request.GET)
    if not form.is_valid():
        return listar(request)
    resposta = HttpResponse(content_type='text/csv; charset=utf-8', headers={
        'Content-Disposition': f'attachment; filename="nexaltri-problemas-{timezone.localdate():%Y-%m-%d}.csv"',
        'X-Content-Type-Options': 'nosniff'})
    resposta.write('\ufeff')
    writer = csv.writer(resposta, delimiter=';', quoting=csv.QUOTE_ALL)
    writer.writerow(['PRB', 'Título', 'Situação', 'Prioridade', 'Equipe', 'Responsável', 'Ciclo atual',
        'Descrição', 'Sintoma', 'Impacto', 'Diagnóstico', 'Contorno', 'Causa raiz', 'Causa confirmada',
        'Erro conhecido', 'Solução definitiva', 'Validação da solução', 'Criado em', 'Atualizado em', 'Início do ciclo', 'Concluído em', 'Encerrado em'])
    def data(valor):
        return timezone.localtime(valor).isoformat() if valor else ''
    for p in base.iterator(chunk_size=500):
        writer.writerow([celula_csv(v) for v in (p.pk, p.titulo, p.get_estado_display(), p.prioridade,
            p.equipe.nome, (p.responsavel.get_full_name() or p.responsavel.username) if p.responsavel else '', p.ciclo_atual,
            p.descricao, p.sintoma, p.impacto, p.diagnostico, p.contorno, p.causa_raiz,
            'Sim' if p.causa_confirmada else 'Não', 'Sim' if p.erro_conhecido else 'Não', p.solucao, p.validacao,
            data(p.criado_em), data(p.atualizado_em), data(p.ciclo_iniciado_em), data(p.concluido_em), data(p.encerrado_em))])
    return resposta
