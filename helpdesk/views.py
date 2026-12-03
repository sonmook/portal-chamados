from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import FileResponse, Http404, HttpResponseBadRequest
from django.views.decorators.http import require_POST, require_http_methods
from django.views.decorators.cache import never_cache
from django.db.models import Q, F, Count, Avg, DurationField, ExpressionWrapper
from django.db.models.functions import Coalesce
from .user_security import bloquear_administradores, validar_pendencias
from .audit import registrar
from .encaminhamento import criar_chamado_encaminhado
from .notificacoes import notificar_atribuicao, notificar_resposta, notificar_resolucao
from .sla import filtrar_sla, ATIVOS
from .operacao import resumo_operacional
from .colunas import COLUNAS, ordem_usuario
from .periodos import datas_periodo, limites_datas
from .estados import FINALIZADOS, EM_ESPERA, AGUARDANDO_SOLICITANTE, EM_ANDAMENTO, RESOLVIDO
from .atendimento import alterar_situacao, ConflitoStatus, pode_reabrir, reabrir_atendimento
from .acesso import chamados_acessiveis, equipes_acessiveis, integrante_ativo, pode_distribuir, filtrar_equipe, comentarios_acessiveis, pode_ver_notas
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib.auth.models import User 
from django.utils import timezone
from django.contrib import messages

from .models import CategoriaFechamento, Chamado, Comentario, Equipe, IntegranteEquipe, RespostaPronta, CicloAtendimento
from .forms import ChamadoForm, ComentarioForm, NovoUsuarioForm, EditarUsuarioForm, ResolucaoForm, RedistribuirChamadoForm, SituacaoForm, ReaberturaForm, NotaInternaForm


@login_required
def dashboard(request):
    """
    Renderiza o painel de indicadores (Dashboard).
    Processa os filtros de data e calcula as métricas (Total, SLA, TMR, Ranking)
    de acordo com o nível de permissão do usuário.
    """
    periodo = request.GET.get('periodo', 'sempre')
    hoje = timezone.localdate()
    
    base_chamados = chamados_acessiveis(request.user)
    base_ciclos = CicloAtendimento.objects.filter(chamado_id__in=base_chamados.values('pk'))
    equipe_filter = request.GET.get('equipe', '')
    base_ciclos = filtrar_equipe(base_ciclos, equipe_filter)
    base_chamados = filtrar_equipe(base_chamados, equipe_filter)

    inicio, fim = datas_periodo(periodo, hoje=hoje)
    if inicio:
        limite_inicial, limite_final = limites_datas(inicio, fim)
        base_ciclos = base_ciclos.filter(chamado__data_criacao__gte=limite_inicial, chamado__data_criacao__lt=limite_final)
        base_chamados = base_chamados.filter(
            data_criacao__gte=limite_inicial, data_criacao__lt=limite_final,
        )

    finalizados = Q(status__in=FINALIZADOS)
    categorias = ('Software', 'Hardware', 'Rede', 'Acessos', 'Outros')
    agregacoes = {
        'total': Count('pk'),
        'abertos': Count('pk', filter=Q(status='Aberto')),
        'em_espera': Count('pk', filter=Q(status__in=EM_ESPERA)),
        'resolvidos': Count('pk', filter=finalizados),
        'vencidos': Count('pk', filter=Q(data_vencimento__lt=timezone.now()) & ~finalizados),
        **{f'categoria_{i}': Count('pk', filter=Q(categoria=categoria))
           for i, categoria in enumerate(categorias)},
    }
    metricas = base_chamados.aggregate(**agregacoes)
    agregacoes_ciclos = dict(
        ciclos_resolvidos=Count('pk'),
        sla_sem_dados=Count('pk', filter=Q(data_fechamento__isnull=True) | Q(data_vencimento__isnull=True)),
    )
    if request.user.is_staff:
        agregacoes_ciclos.update(
            dentro_sla=Count('pk', filter=Q(data_fechamento__lte=F('data_vencimento'))),
            fora_sla=Count('pk', filter=Q(data_fechamento__gt=F('data_vencimento'))),
            tmr=Avg(ExpressionWrapper(Coalesce('data_fechamento', 'data_atualizacao') - F('data_criacao'),
                output_field=DurationField())),
        )
    metricas.update(base_ciclos.aggregate(**agregacoes_ciclos))
    produtividade_equipe = []
    minha_produtividade = tmr_horas = 0
    if request.user.is_staff:
        # Um agrupamento para toda a equipe, incluindo membros sem resoluções.
        membros = User.objects.filter(is_staff=True)
        if not request.user.is_superuser:
            membros = membros.filter(Q(pk__in=IntegranteEquipe.objects.filter(
                equipe_id__in=equipes_acessiveis(request.user).values('pk')
            ).values('usuario_id')) | Q(pk__in=base_ciclos.values('fechado_por_id')) | Q(pk=request.user.pk))
        membros = membros.annotate(
            total_fechados=Count('ciclos_concluidos', filter=Q(
                ciclos_concluidos__in=base_ciclos
            ))
        ).order_by('-total_fechados', 'pk')
        for membro in membros:
            produtividade_equipe.append({
                'username': membro.get_full_name() or membro.username,
                'count': membro.total_fechados,
            })
            if membro.pk == request.user.pk:
                minha_produtividade = membro.total_fechados
        if metricas['tmr'] is not None:
            tmr_horas = round(metricas['tmr'].total_seconds() / 3600, 1)

    context = {
        'periodo_atual': periodo,
        'equipes_filtro': equipes_acessiveis(request.user), 'equipe_filter': equipe_filter,
        'tmr_horas': tmr_horas,
        'em_espera': metricas['em_espera'],
        **{campo: metricas[campo] for campo in ('total', 'abertos', 'resolvidos', 'vencidos', 'sla_sem_dados', 'ciclos_resolvidos')},
        'ultimos_chamados': base_chamados.select_related('solicitante').order_by('-data_criacao')[:5],
        'dados_grafico': [metricas[f'categoria_{i}'] for i in range(len(categorias))],
        'dados_sla': [metricas.get('dentro_sla', 0), metricas.get('fora_sla', 0)],
        'produtividade_equipe': produtividade_equipe,
        'minha_produtividade': minha_produtividade,
    }

    return render(request, 'helpdesk/dashboard.html', context)


@login_required
def lista_chamados(request):
    """
    Exibe a lista de chamados com suporte a busca, filtros e paginação.
    """
    agora = timezone.now()
    equipe_filter = request.GET.get('equipe', '')
    base_equipe = filtrar_equipe(chamados_acessiveis(request.user), equipe_filter)
    chamados_list = base_equipe.order_by('-id')

    # Captura parâmetros da URL
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status')
    categoria_filter = request.GET.get('categoria')
    fila_filter = request.GET.get('fila', '')
    if fila_filter not in ('', 'minha', 'sem_responsavel'):
        fila_filter = ''
    if fila_filter:
        if not (request.user.is_staff or request.user.is_superuser):
            chamados_list = chamados_list.none()
        elif fila_filter == 'minha':
            chamados_list = chamados_list.filter(tecnico_id=request.user.pk, status__in=ATIVOS)
        else:
            chamados_list = chamados_list.filter(tecnico__isnull=True, status__in=ATIVOS)
    sla_filter = request.GET.get('sla', '')
    if sla_filter not in ('', 'proximos', 'vencidos'):
        sla_filter = ''
    chamados_list = filtrar_sla(chamados_list, sla_filter, agora)
    ordenacao = request.GET.get('ordenacao', 'novos')
    if ordenacao not in ('novos', 'interacao_recente', 'sem_interacao'):
        ordenacao = 'novos'

    # Filtro de Busca (Q objects permitem o uso do operador OR | )
    if query:
        busca = Q(titulo__icontains=query) | Q(descricao__icontains=query)
        numero = query.removeprefix('#')
        # IDs fora do limite do banco continuam sendo apenas uma busca textual.
        if numero.isascii() and numero.isdigit() and len(numero) <= 19:
            numero = int(numero)
            if 0 < numero <= 9223372036854775807:
                busca |= Q(pk=numero)
        chamados_list = chamados_list.filter(busca)

    if status_filter:
        chamados_list = chamados_list.filter(status=status_filter)

    if categoria_filter:
        chamados_list = chamados_list.filter(categoria=categoria_filter)

    if ordenacao == 'sem_interacao':
        chamados_list = chamados_list.exclude(status__in=FINALIZADOS).order_by(
            Coalesce('ultima_interacao_em', 'data_criacao').asc(), 'pk'
        )
    elif ordenacao == 'interacao_recente':
        chamados_list = chamados_list.order_by(Coalesce('ultima_interacao_em', 'data_criacao').desc(), '-pk')
    chamados_list = chamados_list.select_related('solicitante', 'solicitante__perfil', 'tecnico', 'tecnico__perfil', 'equipe')

    # Paginação (10 itens por página)
    paginator = Paginator(chamados_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'ordem_colunas': ordem_usuario(request.user),
        'colunas_padrao': list(COLUNAS),
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'categoria_filter': categoria_filter,
        'categorias_filtro': Chamado.CATEGORIA_CHOICES,
        'categoria_nome': dict(Chamado.CATEGORIA_CHOICES).get(categoria_filter, categoria_filter),
        'status_filtro': Chamado.STATUS_CHOICES,
        'resumo_operacional': resumo_operacional(base_equipe, request.user, agora,
            equipe=equipe_filter, fila=fila_filter, sla=sla_filter,
            outros_filtros=bool(query or status_filter or categoria_filter)),
        'fila_filter': fila_filter,
        'sla_filter': sla_filter,
        'ordenacao': ordenacao,
        'equipes_filtro': equipes_acessiveis(request.user), 'equipe_filter': equipe_filter,
    }
    return render(request, 'helpdesk/lista_chamados.html', context)


@login_required
@transaction.atomic
def novo_chamado(request):
    """
    Processa a criação de um novo ticket de suporte.
    """
    if request.method == 'POST':
        form = ChamadoForm(request.POST, request.FILES)
        if form.is_valid():
            chamado = form.save(commit=False)
            chamado.solicitante = request.user
            criar_chamado_encaminhado(chamado)
            return redirect('lista_chamados')
    else:
        form = ChamadoForm()
    return render(request, 'helpdesk/novo_chamado.html', {'form': form})


def _chamado_visivel(user, id, *, bloquear=False):
    chamados = chamados_acessiveis(user).select_related('equipe')
    chamado = get_object_or_404(chamados, pk=id)
    if bloquear:
        get_object_or_404(Equipe.objects.select_for_update(), pk=chamado.equipe_id)
        chamado = get_object_or_404(chamados.select_for_update(), pk=id, equipe_id=chamado.equipe_id)
    return chamado


def _exigir_responsavel(user, chamado):
    if chamado.tecnico_id != user.pk or not integrante_ativo(user, chamado.equipe_id):
        raise PermissionDenied


def _contexto_detalhes(usuario, chamado, *, form=None, resolucao_form=None, situacao_form=None,
        pagina_historico=None, reabertura_form=None, pagina_ciclos=None, nota_form=None, pagina_ativos=None):
    ativo = chamado.status not in FINALIZADOS and chamado.equipe.ativa
    tecnico_responsavel = ativo and chamado.tecnico_id == usuario.pk and integrante_ativo(usuario, chamado.equipe_id)
    contexto = {
        'chamado': chamado,
        'comentarios': comentarios_acessiveis(usuario).filter(chamado=chamado).select_related(
            'autor', 'autor__perfil').order_by('data_criacao', 'pk'),
        'form': form if form is not None else ComentarioForm(),
        'pode_adicionar_nota': ativo and pode_ver_notas(usuario, chamado),
        'nota_form': nota_form if nota_form is not None else NotaInternaForm(prefix='nota', initial={
            'versao_status': chamado.versao_status, 'versao_atribuicao': chamado.versao_atribuicao}),
        'abrir_nota': nota_form is not None and bool(nota_form.errors),
        'resolucao_form': resolucao_form if resolucao_form is not None else ResolucaoForm(initial={
            'versao_status': chamado.versao_status, 'versao_atribuicao': chamado.versao_atribuicao}),
        'reabertura_form': reabertura_form if reabertura_form is not None else ReaberturaForm(initial={
            'versao_status': chamado.versao_status, 'versao_atribuicao': chamado.versao_atribuicao}),
        'pode_reabrir': pode_reabrir(usuario, chamado),
        'pode_ver_fechamento': pode_ver_notas(usuario, chamado),
        'ciclos_concluidos': Paginator(chamado.ciclos_concluidos.select_related('equipe', 'fechado_por'), 10).get_page(pagina_ciclos),
        'ciclos_expandidos': bool(pagina_ciclos),
        'abrir_resolucao': resolucao_form is not None and bool(resolucao_form.errors),
        'situacao_form': situacao_form if situacao_form is not None else SituacaoForm(initial={
            'status': chamado.status, 'versao_status': chamado.versao_status,
            'versao_atribuicao': chamado.versao_atribuicao,
        }),
        'historico_status': Paginator(chamado.historico_status.select_related('autor'), 20).get_page(pagina_historico),
        'historico_expandido': bool(pagina_historico),
        'ativo': ativo,
        'pode_responder': ativo and (chamado.solicitante_id == usuario.pk or tecnico_responsavel),
        'pode_fechar': tecnico_responsavel,
        'respostas_prontas': list(RespostaPronta.objects.filter(ativa=True).values('pk', 'nome')) if tecnico_responsavel else [],
        'pode_assumir': ativo and chamado.tecnico_id is None and integrante_ativo(usuario, chamado.equipe_id),
        'pode_distribuir': pode_distribuir(usuario, chamado),
    }

    if pode_ver_notas(usuario, chamado):
        from .problemas import problemas_acessiveis
        contexto['problemas_relacionados'] = problemas_acessiveis(usuario).filter(
            vinculos_chamados__chamado=chamado).distinct().order_by('-pk')
        from .ativos import ativos_acessiveis, pode_vincular_ativo
        from .inventario import VinculoAtivoForm
        contexto.update(
            pode_ver_ativo=True,
            pode_vincular_ativo=pode_vincular_ativo(usuario, chamado),
            ativo_form=VinculoAtivoForm(chamado),
            ativo_consultavel=bool(chamado.ativo_id and ativos_acessiveis(usuario).filter(pk=chamado.ativo_id).exists()),
            historico_ativos=Paginator(chamado.historico_ativos.select_related('autor'), 10).get_page(pagina_ativos),
            ativo_expandido=bool(pagina_ativos),
        )
    return contexto


@login_required
@never_cache
@transaction.atomic
def detalhes_chamado(request, id):
    chamado = _chamado_visivel(request.user, id, bloquear=request.method == 'POST')
    contexto = _contexto_detalhes(request.user, chamado, pagina_historico=request.GET.get('historico_page'),
        pagina_ciclos=request.GET.get('ciclos_page'), pagina_ativos=request.GET.get('ativos_page'))
    if request.method == 'POST':
        if not contexto['pode_responder']:
            raise PermissionDenied
        form = ComentarioForm(request.POST, request.FILES)
        if form.is_valid():
            comentario = form.save(commit=False)
            comentario.chamado = chamado
            comentario.autor = request.user
            if chamado.status == AGUARDANDO_SOLICITANTE and chamado.solicitante_id == request.user.pk:
                try:
                    alterar_situacao(chamado, request.user, EM_ANDAMENTO,
                        'Atendimento retomado após resposta do solicitante.', notificar=False)
                except ConflitoStatus:
                    form.add_error(None, 'O chamado foi alterado. Atualize a página antes de reenviar sua resposta.')
                    contexto['form'] = form
                    return render(request, 'helpdesk/detalhes_chamado.html', contexto, status=409)
            comentario.save()
            notificar_resposta(comentario)
            return redirect('detalhes_chamado', id=chamado.id)
        contexto['form'] = form
    return render(request, 'helpdesk/detalhes_chamado.html', contexto)


@login_required
@require_POST
@never_cache
@transaction.atomic
def adicionar_nota_interna(request, id):
    chamado = _chamado_visivel(request.user, id, bloquear=True)
    ator = get_object_or_404(User.objects.select_for_update(), pk=request.user.pk, is_active=True)
    if chamado.status in FINALIZADOS or not chamado.equipe.ativa or not pode_ver_notas(ator, chamado):
        raise PermissionDenied
    form = NotaInternaForm(request.POST, request.FILES, prefix='nota')
    codigo = 400
    if form.is_valid():
        # Escrita condicional sem mudar a versão ou os dados públicos do atendimento.
        atual = Chamado.objects.filter(pk=chamado.pk, equipe_id=chamado.equipe_id, status=chamado.status,
            versao_status=form.cleaned_data['versao_status'],
            versao_atribuicao=form.cleaned_data['versao_atribuicao']).update(versao_status=F('versao_status'))
        if not atual:
            form.add_error(None, 'O chamado foi alterado. Carregue os dados atuais antes de salvar a nota.')
            codigo = 409
        else:
            nota = form.save(commit=False)
            nota.chamado = chamado
            nota.autor = ator
            nota.interna = True
            nota.save()
            notificar_resposta(nota)
            messages.success(request, 'Nota interna registrada para a equipe de TI.')
            return redirect('detalhes_chamado', id=chamado.pk)
    contexto = _contexto_detalhes(request.user, chamado, nota_form=form)
    return render(request, 'helpdesk/detalhes_chamado.html', contexto, status=codigo)


@login_required
@require_POST
@never_cache
@transaction.atomic
def atualizar_status(request, id):
    chamado = _chamado_visivel(request.user, id, bloquear=True)
    _exigir_responsavel(request.user, chamado)
    if chamado.status in FINALIZADOS:
        raise PermissionDenied
    form = SituacaoForm(request.POST)
    codigo = 400
    if form.is_valid():
        try:
            mudou = alterar_situacao(chamado, request.user, form.cleaned_data['status'],
                form.cleaned_data['motivo'], versao_esperada=form.cleaned_data['versao_status'],
                atribuicao_esperada=form.cleaned_data['versao_atribuicao'])
        except ConflitoStatus:
            form.add_error(None, 'O chamado foi alterado em outra página. Reabra o atendimento antes de salvar.')
            codigo = 409
        else:
            messages.success(request, 'Situação atualizada.' if mudou else 'A situação já estava selecionada.')
            return redirect('detalhes_chamado', id=chamado.id)
    contexto = _contexto_detalhes(request.user, chamado, situacao_form=form)
    return render(request, 'helpdesk/detalhes_chamado.html', contexto, status=codigo)


@login_required
@require_POST
@never_cache
@transaction.atomic
def fechar_chamado(request, id):
    chamado = _chamado_visivel(request.user, id, bloquear=True)
    _exigir_responsavel(request.user, chamado)
    if chamado.status in FINALIZADOS:
        raise PermissionDenied
    form = ResolucaoForm(request.POST, request.FILES)
    if not form.is_valid():
        contexto = _contexto_detalhes(request.user, chamado, resolucao_form=form)
        return render(request, 'helpdesk/detalhes_chamado.html', contexto, status=400)
    categoria = CategoriaFechamento.objects.select_for_update().get(pk=form.cleaned_data['categoria_fechamento'].pk)
    if not categoria.ativa:
        form.add_error('categoria_fechamento', 'Esta categoria foi desativada. Escolha uma categoria disponível.')
        return render(request, 'helpdesk/detalhes_chamado.html',
            _contexto_detalhes(request.user, chamado, resolucao_form=form), status=400)
    fechamento = {campo: form.cleaned_data[campo] for campo in ('sintoma', 'diagnostico', 'causa_confirmada')}
    fechamento.update(categoria_fechamento_id=categoria.pk, categoria_fechamento_nome=categoria.nome,
        solucao=form.cleaned_data['resolucao'])
    try:
        alterar_situacao(chamado, request.user, RESOLVIDO, 'Solução registrada pelo responsável.', notificar=False,
            versao_esperada=form.cleaned_data['versao_status'],
            atribuicao_esperada=form.cleaned_data['versao_atribuicao'], fechamento=fechamento)
    except ConflitoStatus:
        form.add_error(None, 'O chamado foi alterado. Reabra o atendimento antes de registrar a solução.')
        contexto = _contexto_detalhes(request.user, chamado, resolucao_form=form)
        return render(request, 'helpdesk/detalhes_chamado.html', contexto, status=409)
    texto_resolucao = form.cleaned_data['resolucao']
    Comentario.objects.create(
        chamado=chamado,
        autor=request.user,
        texto=f"✅ TICKET ENCERRADO POR TI - SOLUÇÃO:\n\n{texto_resolucao}",
        anexo=form.cleaned_data['anexo_resolucao'],
    )
    # A transição registrou situação, autor e data; o comentário atualizou a interação.
    chamado.save(update_fields=['status', 'fechado_por', 'data_fechamento', 'data_atualizacao', 'data_vencimento'])
    from .conquistas import registrar_resolucao
    for conquista in registrar_resolucao(chamado):
        messages.success(request, f'Conquista desbloqueada: {conquista.nome}{" · "+conquista.get_nivel_display() if conquista.nivel else ""}!')
    notificar_resolucao(chamado, request.user.pk)
    return redirect('detalhes_chamado', id=chamado.id)


@login_required
@require_POST
@never_cache
@transaction.atomic
def reabrir_chamado(request, id):
    chamado = _chamado_visivel(request.user, id)
    if not pode_reabrir(request.user, chamado):
        raise PermissionDenied
    form = ReaberturaForm(request.POST)
    codigo = 400
    if form.is_valid():
        try:
            reabrir_atendimento(chamado, request.user, form.cleaned_data['motivo_reabertura'],
                versao_esperada=form.cleaned_data['versao_status'],
                atribuicao_esperada=form.cleaned_data['versao_atribuicao'])
        except ConflitoStatus:
            form.add_error(None, 'O chamado foi alterado. Carregue os dados atuais antes de reabrir.')
            codigo = 409
        else:
            messages.success(request, 'Chamado reaberto. Um novo ciclo de atendimento e SLA foi iniciado.')
            return redirect('detalhes_chamado', id=chamado.pk)
    contexto = _contexto_detalhes(request.user, chamado, reabertura_form=form)
    return render(request, 'helpdesk/detalhes_chamado.html', contexto, status=codigo)


@login_required
@require_POST
@transaction.atomic
def assumir_chamado(request, chamado_id):
    chamado = _chamado_visivel(request.user, chamado_id, bloquear=True)
    if not integrante_ativo(request.user, chamado.equipe_id):
        raise PermissionDenied
    get_object_or_404(User.objects.select_for_update(), pk=request.user.pk, is_active=True, is_staff=True)
    # A atualização condicional impede sobrescrever uma atribuição concorrente.
    atualizado = Chamado.objects.filter(pk=chamado.pk, tecnico__isnull=True).exclude(
        status__in=FINALIZADOS
    ).update(tecnico=request.user, data_atualizacao=timezone.now(), versao_atribuicao=F('versao_atribuicao') + 1)
    if atualizado:
        registrar('helpdesk.chamado', chamado.pk, 'alterado', {'tecnico_id': {'antes': None, 'depois': request.user.pk}})
        notificar_atribuicao(chamado, request.user.pk, None, chamado.equipe_id)
        messages.success(request, "Você assumiu o chamado.")
    return redirect('detalhes_chamado', id=chamado.id)


@login_required
@require_http_methods(['GET', 'POST'])
@transaction.atomic
def redistribuir_chamado(request, id):
    chamado = _chamado_visivel(request.user, id)
    if not pode_distribuir(request.user, chamado):
        raise PermissionDenied
    destino_id = request.POST.get('equipe') if request.method == 'POST' else request.GET.get('destino', chamado.equipe_id)
    try:
        destino_id = int(destino_id)
    except (TypeError, ValueError):
        destino_id = chamado.equipe_id
    form = RedistribuirChamadoForm(request.POST if request.method == 'POST' else None,
                                  chamado=chamado, initial={'equipe': destino_id})
    status = 200
    if request.method == 'POST' and form.is_valid():
        destino = form.cleaned_data['equipe']
        # Equipes antes dos chamados: a edição de integrantes usa os mesmos bloqueios.
        list(Equipe.objects.select_for_update().filter(pk__in=sorted({chamado.equipe_id, destino.pk})).order_by('pk'))
        chamado = _chamado_visivel(request.user, id, bloquear=True)
        if not pode_distribuir(request.user, chamado):
            raise PermissionDenied
        if not Equipe.objects.filter(pk=destino.pk, ativa=True).exists():
            form.add_error('equipe', 'A equipe de destino foi desativada. Escolha outra.')
        else:
            tecnico = form.cleaned_data['tecnico']
            if tecnico:
                tecnico = get_object_or_404(User.objects.select_for_update(), pk=tecnico.pk, is_active=True, is_staff=True)
                if not integrante_ativo(tecnico, destino.pk):
                    raise PermissionDenied
            anterior = form.cleaned_data['responsavel_anterior']
            atualizado = Chamado.objects.filter(
                pk=id, tecnico_id=anterior, equipe_id=form.cleaned_data['equipe_anterior'],
                versao_atribuicao=form.cleaned_data['versao_atribuicao'],
            ).exclude(status__in=FINALIZADOS).update(
                equipe=destino, tecnico=tecnico, data_atualizacao=timezone.now(),
                versao_atribuicao=F('versao_atribuicao') + 1,
            )
            if atualizado:
                alteracoes = {'tecnico_id': {'antes': anterior, 'depois': tecnico.pk if tecnico else None},
                              'motivo': form.cleaned_data['motivo']}
                if chamado.equipe_id != destino.pk:
                    alteracoes['equipe_id'] = {'antes': chamado.equipe_id, 'depois': destino.pk}
                registrar('helpdesk.chamado', id, 'redistribuido', alteracoes)
                notificar_atribuicao(chamado, request.user.pk, anterior, chamado.equipe_id)
                messages.success(request, 'Chamado redistribuído e registrado na auditoria.')
                # O coordenador pode deixar de ter acesso após encaminhar a outra equipe.
                return redirect('lista_chamados')
            form.add_error(None, 'O chamado foi alterado por outra pessoa. Reabra a página antes de transferir.')
            status = 409
    return render(request, 'helpdesk/redistribuir_chamado.html', {
        'form': form, 'chamado': chamado, 'equipes_destino': Equipe.objects.filter(ativa=True), 'destino_id': destino_id,
    }, status=status)


@login_required
@require_POST
@transaction.atomic
def devolver_chamado(request, chamado_id):
    chamado = _chamado_visivel(request.user, chamado_id, bloquear=True)
    _exigir_responsavel(request.user, chamado)
    if chamado.status in FINALIZADOS:
        raise PermissionDenied
    tecnico_anterior = chamado.tecnico_id
    chamado.tecnico = None
    chamado.versao_atribuicao += 1
    chamado.save()
    notificar_atribuicao(chamado, request.user.pk, tecnico_anterior, chamado.equipe_id)
    messages.warning(request, "Chamado devolvido para a fila.")
    return redirect('detalhes_chamado', id=chamado.id)


# ==========================================
# FUNÇÕES ADMINISTRATIVAS (GERENCIAMENTO DE USUÁRIOS)
# ==========================================

@login_required
def gerenciar_usuarios(request):
    """
    Lista todos os usuários do sistema com barra de pesquisa. 
    Acesso restrito a superusuários.
    """
    if not request.user.is_superuser:
        return redirect('lista_chamados')
        
    usuarios = User.objects.all().order_by('-is_active', 'first_name')
    query = request.GET.get('q')
    
    if query:
        usuarios = usuarios.filter(
            Q(username__icontains=query) | 
            Q(first_name__icontains=query) | 
            Q(last_name__icontains=query) | 
            Q(email__icontains=query)
        )
        
    return render(request, 'helpdesk/gerenciar_usuarios.html', {
        'usuarios': usuarios,
        'query': query
    })


@login_required
@transaction.atomic
def criar_usuario(request):
    """
    Permite a criação manual de contas através da interface.
    """
    if not request.user.is_superuser:
        return redirect('lista_chamados')

    if request.method == 'POST':
        form = NovoUsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_chamados')
    else:
        form = NovoUsuarioForm()
        
    return render(request, 'helpdesk/criar_usuario.html', {'form': form})


@login_required
@transaction.atomic
def editar_usuario(request, user_id):
    """
    Permite a edição dos dados e nível de acesso de um usuário específico.
    """
    if not request.user.is_superuser:
        return redirect('lista_chamados')
        
    bloquear_administradores()
    usuario = get_object_or_404(User.objects.select_for_update(), id=user_id)
    
    if request.method == 'POST':
        form = EditarUsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, f'Usuário {usuario.username} atualizado com sucesso!')
            return redirect('gerenciar_usuarios')
    else:
        form = EditarUsuarioForm(instance=usuario)
        
    pendentes = Chamado.objects.filter(tecnico_id=user_id).exclude(status__in=FINALIZADOS).order_by('pk')
    from .models import Problema
    from .estados_problemas import PENDENTES
    problemas_pendentes = Problema.objects.filter(responsavel_id=user_id, estado__in=PENDENTES).order_by('pk')
    from .models import Mudanca
    from .estados_mudancas import PENDENTES as MUDANCAS_PENDENTES
    mudancas_pendentes = Mudanca.objects.filter(responsavel_id=user_id, estado__in=MUDANCAS_PENDENTES).order_by('pk')
    return render(request, 'helpdesk/editar_usuario.html', {
        'form': form, 'usuario': usuario, 'pendentes': pendentes[:20], 'total_pendentes': pendentes.count(),
        'problemas_pendentes': problemas_pendentes[:20], 'total_problemas_pendentes': problemas_pendentes.count(),
        'mudancas_pendentes': mudancas_pendentes[:20], 'total_mudancas_pendentes': mudancas_pendentes.count(),
    })


@login_required
@require_POST
@transaction.atomic
def alternar_status_usuario(request, user_id):
    """
    Ativa ou desativa o acesso de um usuário ao sistema.
    Impede que o administrador desative a própria conta por acidente.
    """
    if not request.user.is_superuser:
        return redirect('lista_chamados')
        
    bloquear_administradores()
    usuario = get_object_or_404(User.objects.select_for_update(), id=user_id)
    
    if usuario == request.user:
        messages.error(request, "Você não pode desativar sua própria conta.")
        return redirect('gerenciar_usuarios')
        
    try:
        validar_pendencias(usuario.pk, not usuario.is_active, usuario.is_staff)
    except ValidationError as erro:
        messages.error(request, erro.messages[0])
        return redirect('editar_usuario', user_id=user_id)
    usuario.is_active = not usuario.is_active
    usuario.save()
    
    status = "ativado" if usuario.is_active else "inativado"
    messages.success(request, f'Usuário {usuario.username} {status} com sucesso!')
    return redirect('gerenciar_usuarios')

@login_required
def baixar_anexo(request, id, comentario_id=None):
    chamado = _chamado_visivel(request.user, id)
    if comentario_id is None:
        arquivo = chamado.anexo
    else:
        arquivo = get_object_or_404(comentarios_acessiveis(request.user), chamado=chamado, pk=comentario_id).anexo
    if not arquivo:
        raise Http404
    try:
        aberto = arquivo.open('rb')
    except FileNotFoundError:
        raise Http404
    resposta = FileResponse(aberto, as_attachment=True, content_type='application/octet-stream')
    resposta['X-Content-Type-Options'] = 'nosniff'
    resposta['Content-Security-Policy'] = "sandbox; default-src 'none'"
    resposta['Cache-Control'] = 'private, no-store'
    return resposta
