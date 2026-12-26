"""Serviços transacionais de mudanças. Não executam infraestrutura nem atendimento."""
from datetime import datetime
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import F, Q
from django.utils import timezone

from .acesso import equipes_acessiveis, integrante_ativo
from .audit import registrar
from .estados_mudancas import (PLANEJAMENTO, APROVACAO, APROVADA, REPROVADA,
    EXECUCAO, VALIDACAO, REVERSAO, CONCLUIDA, REVERTIDA, FALHOU, CANCELADA,
    FINAIS, PENDENTES, EM_EXECUCAO, ANTES_EXECUCAO)
from .models import (Equipe, IntegranteEquipe, Problema, Ativo, Mudanca, RevisaoMudanca,
    DecisaoMudanca, ExecucaoMudanca, ParticipanteExecucaoMudanca, EventoMudanca,
    NotaMudanca, VinculoMudancaProblema, VinculoMudancaAtivo)
from .user_security import bloquear_administradores

PLANO = ('titulo', 'objetivo', 'escopo', 'impacto', 'risco', 'justificativa_risco',
    'janela_inicio', 'janela_fim', 'plano_execucao', 'plano_validacao', 'plano_reversao', 'irreversibilidade')
RELATOS = ('relato_execucao', 'validacao', 'relato_reversao', 'impacto_residual', 'encaminhamento')
ACOES = {'criado': 'Cadastro', 'planejamento': 'Plano atualizado', 'responsabilidade': 'Responsabilidade alterada',
    'assumir': 'Responsabilidade assumida', 'submeter': 'Revisão submetida', 'aprovar': 'Revisão aprovada',
    'reprovar': 'Revisão reprovada', 'replanejar': 'Retorno ao planejamento', 'iniciar': 'Execução iniciada',
    'validar': 'Execução registrada', 'concluir': 'Conclusão aceita', 'reverter': 'Reversão iniciada',
    'revertida': 'Reversão aceita', 'falhou': 'Falha registrada', 'cancelar': 'Cancelamento',
    'nota': 'Nota interna', 'vinc_problema': 'PRB relacionado', 'desv_problema': 'PRB desvinculado',
    'vinc_ativo': 'Ativo relacionado', 'desv_ativo': 'Ativo desvinculado', 'relato': 'Relato atualizado'}


class ConflitoMudanca(Exception):
    pass


def administrador(u):
    return u.is_active and u.is_staff and u.is_superuser


def mudancas_acessiveis(u):
    if administrador(u):
        return Mudanca.objects.all()
    if u.is_active and u.is_staff:
        return Mudanca.objects.filter(equipe_id__in=equipes_acessiveis(u).values('pk'))
    return Mudanca.objects.none()


def coordenador(u, m):
    return integrante_ativo(u, m.equipe_id) and IntegranteEquipe.objects.filter(
        equipe_id=m.equipe_id, usuario_id=u.pk, coordenador=True).exists()


def executor_elegivel(u, equipe):
    return bool(u and equipe.ativa and (administrador(u) or integrante_ativo(u, equipe.pk)))


def independente(u, m, revisao=None):
    r = revisao or m.revisao_atual
    if not r or not isinstance(r.plano, dict) or not isinstance(r.autores, list) or not all(
            type(pk) is int and pk > 0 for pk in r.autores):
        return False
    responsavel = r.plano.get('responsavel_id')
    if responsavel is not None and type(responsavel) is not int:
        return False
    return u.pk not in {m.criado_por_id, responsavel, *r.autores}


def participou(u, m):
    return ParticipanteExecucaoMudanca.objects.filter(execucao__mudanca=m, usuario=u).exists()


def _papel_mudanca(u, m):
    acesso = bool(u.is_active and (administrador(u) or integrante_ativo(u, m.equipe_id)))
    coord = acesso and (administrador(u) or coordenador(u, m))
    return acesso, coord


def _condicoes_aceite(u, m, *, coord=None):
    if coord is None:
        _, coord = _papel_mudanca(u, m)
    participante = participou(u, m) if coord or m.estado in EM_EXECUCAO else False
    return dict(papel=coord, participou=participante, finalizador=coord and not participante)


def permissoes(u, m):
    acesso, coord = _papel_mudanca(u, m)
    editor = acesso and (coord or u.pk in (m.criado_por_id, m.responsavel_id))
    executor = acesso and m.responsavel_id == u.pk and executor_elegivel(u, m.equipe)
    finalizador = _condicoes_aceite(u, m, coord=coord)['finalizador']
    return {'consultar': acesso, 'editar': editor and m.estado == PLANEJAMENTO,
        'submeter': editor and m.estado == PLANEJAMENTO,
        'replanejar': editor and m.estado in (APROVACAO, APROVADA, REPROVADA),
        'decidir': coord and m.estado == APROVACAO and independente(u, m),
        'distribuir': coord and m.estado in (PLANEJAMENTO, *EM_EXECUCAO),
        'assumir': acesso and m.estado == PLANEJAMENTO and not m.responsavel_id and executor_elegivel(u, m.equipe),
        'iniciar': executor and m.estado == APROVADA,
        'validar': executor and m.estado == EXECUCAO,
        'relato': executor and m.estado in EM_EXECUCAO,
        'reverter': (executor or coord) and m.estado in (EXECUCAO, VALIDACAO),
        'concluir': finalizador and m.estado == VALIDACAO,
        'revertida': finalizador and m.estado == REVERSAO,
        'falhou': finalizador and m.estado in EM_EXECUCAO,
        'cancelar': editor and m.estado in ANTES_EXECUCAO,
        'nota': acesso and m.estado in PENDENTES,
        'vincular': editor and m.estado == PLANEJAMENTO}


def orientar_aceite(u, m, p, execucao):
    """Apresenta as mesmas condições de papel/participação usadas nas permissões."""
    if m.estado in FINAIS:
        return dict(mensagem='Esta mudança está encerrada. Não há novo aceite a registrar.', complemento='')
    if m.estado not in EM_EXECUCAO:
        return None
    condicoes = _condicoes_aceite(u, m)
    complemento = ('Aceitar e concluir exige situação Em validação; Aceitar restauração e encerrar exige '
        'Em reversão. Encerrar como falha é permitido nas situações de execução, validação e reversão. '
        'Cada ação exige seus relatos e confirmação do resultado; as condições são conferidas novamente ao registrar.')
    if execucao is None:
        mensagem = 'Os dados de execução e participação não estão disponíveis neste registro. Não é possível reconstruir um aceite ou seus participantes.'
    elif condicoes['participou']:
        mensagem = ('Você participou desta execução e não pode dar aceite, inclusive após passagem de executor '
            'ou início da reversão. A restrição também vale para coordenadores e administradores participantes. '
            'O aceite exige outra conta autorizada, com papel elegível e sem participação.')
    elif not condicoes['papel']:
        mensagem = ('Seu papel atual não permite dar aceite. É necessária uma conta autorizada de coordenação '
            'da equipe ou administração, sem participação nesta execução. A ausência de participação, sozinha, não concede permissão.')
    elif p['concluir']:
        mensagem = 'Sua conta atende às condições de independência e papel para Aceitar e concluir nesta situação.'
    elif p['revertida']:
        mensagem = 'Sua conta atende às condições de independência e papel para Aceitar restauração e encerrar nesta situação.'
    else:
        mensagem = ('Sua conta atende às condições de independência e papel. Para Aceitar e concluir, '
            'aguarde o envio para validação; Encerrar como falha exige registrar o resultado efetivo.')
    return dict(mensagem=mensagem, complemento=complemento)


def _exigir(u, m, operacao):
    if not permissoes(u, m)[operacao]:
        raise PermissionDenied


def _texto(valor, limite, campo='motivo', obrigatorio=True):
    valor = valor.strip() if isinstance(valor, str) else ''
    if (obrigatorio and not valor) or len(valor) > limite:
        raise ValidationError({campo: f'Preencha um texto de até {limite} caracteres.'})
    return valor


def _autores(m, u):
    return sorted({m.criado_por_id, *m.autores_plano, u.pk})


def _usuarios(ids):
    bloquear_administradores()
    return {u.pk: u for u in User.objects.select_for_update().filter(pk__in=set(ids)-{None}).order_by('pk')}


def _bloquear(pk, ator, versao, *, destino_id=None, responsavel_id=None, problema_id=None, ativo_id=None):
    observado = Mudanca.objects.filter(pk=pk).values('equipe_id').first()
    if not observado:
        raise PermissionDenied
    prb_ids = set(VinculoMudancaProblema.objects.filter(mudanca_id=pk, vigente=True).values_list('problema_id', flat=True))
    ativo_ids = set(VinculoMudancaAtivo.objects.filter(mudanca_id=pk, vigente=True).values_list('ativo_id', flat=True))
    prb_ids |= {problema_id} - {None}
    ativo_ids |= {ativo_id} - {None}
    prb_equipes = dict(Problema.objects.filter(pk__in=prb_ids).values_list('pk', 'equipe_id'))
    ativo_equipes = dict(Ativo.objects.filter(pk__in=ativo_ids).values_list('pk', 'equipe_id'))
    equipe_ids = {observado['equipe_id'], destino_id, *prb_equipes.values(), *ativo_equipes.values()} - {None}
    equipes = {e.pk: e for e in Equipe.objects.select_for_update().filter(pk__in=equipe_ids).order_by('pk')}
    m = Mudanca.objects.select_for_update().filter(pk=pk, equipe_id=observado['equipe_id']).first()
    if not m or m.versao != versao:
        raise ConflitoMudanca
    m.equipe = equipes[m.equipe_id]
    list(m.revisoes.select_for_update().order_by('pk'))
    list(ExecucaoMudanca.objects.select_for_update().filter(mudanca=m).order_by('pk'))
    prbs = {p.pk: p for p in Problema.objects.select_for_update().filter(pk__in=prb_ids).order_by('pk')}
    ativos = {a.pk: a for a in Ativo.objects.select_for_update().filter(pk__in=ativo_ids).order_by('pk')}
    if any(p.equipe_id != prb_equipes[p.pk] for p in prbs.values()) or any(
            a.equipe_id != ativo_equipes[a.pk] for a in ativos.values()):
        raise ConflitoMudanca
    candidatos = set(IntegranteEquipe.objects.filter(equipe_id__in=equipe_ids, coordenador=True).values_list('usuario_id', flat=True))
    candidatos.update(User.objects.filter(is_active=True, is_staff=True, is_superuser=True).values_list('pk', flat=True))
    aprovador_id = DecisaoMudanca.objects.filter(revisao_id=m.revisao_atual_id).values_list('autor_id', flat=True).first()
    usuarios = _usuarios({ator.pk, m.responsavel_id, responsavel_id, aprovador_id, *candidatos})
    u = usuarios.get(ator.pk)
    if not u or not permissoes(u, m)['consultar']:
        raise PermissionDenied
    return m, u, equipes, usuarios, prbs, ativos


def _registrar(m, u, acao, valores=None, motivo='', **referencia):
    valores = valores or {}
    alteracoes = {c: {'alterado': True} for c in valores}
    if 'estado' in valores:
        alteracoes['estado'] = {'antes': m.get_estado_display(),
            'depois': dict(m._meta.get_field('estado').choices)[valores['estado']]}
    for c, v in valores.items():
        setattr(m, c, v)
    m.full_clean()
    agora = timezone.now()
    if not Mudanca.objects.filter(pk=m.pk, versao=m.versao).update(
            **valores, versao=F('versao')+1, atualizado_em=agora):
        raise ConflitoMudanca
    m.versao += 1
    m.atualizado_em = agora
    EventoMudanca.objects.create(mudanca=m, autor=u, acao=acao, versao=m.versao,
        motivo=motivo, alteracoes=alteracoes, **referencia)
    registrar('helpdesk.mudanca', m.pk, acao, {c: {'alterado': True} for c in valores})
    return m


@transaction.atomic
def criar_mudanca(ator, dados):
    if dados.get('versao_atual') != 0:
        raise ConflitoMudanca
    equipe = Equipe.objects.select_for_update().get(pk=dados['equipe'].pk)
    responsavel_id = dados['responsavel'].pk if dados.get('responsavel') else None
    usuarios = _usuarios({ator.pk, responsavel_id})
    u = usuarios.get(ator.pk)
    if not u or not equipe.ativa or not (administrador(u) or integrante_ativo(u, equipe.pk)):
        raise PermissionDenied
    if responsavel_id and not executor_elegivel(usuarios.get(responsavel_id), equipe):
        raise ValidationError({'responsavel': 'Escolha executor ativo da equipe ou administrador ativo.'})
    m = Mudanca(equipe=equipe, responsavel_id=responsavel_id, criado_por=u,
        autores_plano=[u.pk], **{c: dados[c] for c in PLANO if c in dados})
    m.full_clean()
    m.save()
    EventoMudanca.objects.create(mudanca=m, autor=u, acao='criado', versao=m.versao,
        alteracoes={c: {'alterado': True} for c in (*PLANO, 'equipe', 'responsavel')})
    registrar('helpdesk.mudanca', m.pk, 'criado', {'cadastro': {'alterado': True}})
    return m


@transaction.atomic
def editar_mudanca(pk, ator, dados):
    m, u, *_ = _bloquear(pk, ator, dados.get('versao_atual'))
    _exigir(u, m, 'editar')
    valores = {}
    for c in PLANO:
        if c in dados:
            v = dados[c].strip() if isinstance(dados[c], str) else dados[c]
            if v != getattr(m, c):
                valores[c] = v
    if not valores:
        return m, False
    valores['autores_plano'] = _autores(m, u)
    return _registrar(m, u, 'planejamento', valores), True


def referencias(m):
    return {'problemas': list(m.vinculos_problemas.filter(vigente=True).order_by('pk').values_list('problema_id', flat=True)),
        'ativos': [{'ativo_id': v.ativo_id, 'patrimonio': v.patrimonio, 'nome': v.nome}
            for v in m.vinculos_ativos.filter(vigente=True).order_by('pk')]}


def _validar_referencias(m, prbs, ativos):
    refs = referencias(m)
    if any(pk not in prbs or prbs[pk].equipe_id != m.equipe_id for pk in refs['problemas']) or any(
            a['ativo_id'] not in ativos or ativos[a['ativo_id']].equipe_id != m.equipe_id or
            ativos[a['ativo_id']].status == 'baixado' for a in refs['ativos']):
        raise ValidationError('Referências mudaram de equipe ou disponibilidade. Replaneje e revise os vínculos.')


def aprovadores_disponiveis(m):
    return User.objects.filter(is_active=True, is_staff=True).filter(
        Q(is_superuser=True) | Q(vinculos_equipes__equipe_id=m.equipe_id,
            vinculos_equipes__equipe__ativa=True, vinculos_equipes__coordenador=True)
    ).exclude(pk__in={m.criado_por_id, m.responsavel_id, *m.autores_plano}-{None}).distinct()


def avaliar_prontidao(m, *, agora=None, usuarios=None, prbs=None, ativos=None):
    """Diagnóstico do plano salvo, sem escrita; a transição usa os objetos bloqueados."""
    agora = agora if agora is not None else timezone.now()
    itens = []

    def incluir(codigo, rotulo, pronto, mensagem, correcao='', campo=''):
        itens.append(dict(codigo=codigo, rotulo=rotulo, pronto=bool(pronto),
            mensagem=mensagem, correcao=correcao, campo=campo))

    incluir('estado', 'Situação', m.estado == PLANEJAMENTO, 'A mudança precisa estar em Planejamento.')
    for c in ('objetivo', 'escopo', 'impacto', 'risco', 'justificativa_risco',
            'plano_execucao', 'plano_validacao', 'plano_reversao'):
        nome = Mudanca._meta.get_field(c).verbose_name
        incluir(c, nome.capitalize(), bool(getattr(m, c).strip()),
            f'Complete o planejamento: {nome}.', 'plano', c)
    incluir('janela', 'Janela futura', m.janela_inicio and m.janela_fim and
        m.janela_inicio > agora and m.janela_fim > m.janela_inicio,
        'A submissão exige janela futura completa, com fim depois do início.', 'plano', 'janela_inicio')
    incluir('equipe', 'Equipe ativa', m.equipe.ativa, 'Escolha uma equipe ativa antes de submeter.', 'responsabilidade')
    executor = usuarios.get(m.responsavel_id) if usuarios is not None else m.responsavel
    incluir('executor', 'Responsável executor', executor_elegivel(executor, m.equipe),
        'Defina um executor ativo e elegível antes de submeter.', 'responsabilidade')
    refs = referencias(m)
    if prbs is None:
        prbs = {p.pk: p for p in Problema.objects.filter(pk__in=refs['problemas'])}
    if ativos is None:
        ativos = {a.pk: a for a in Ativo.objects.filter(pk__in=[v['ativo_id'] for v in refs['ativos']])}
    try:
        _validar_referencias(m, prbs, ativos)
        referencias_validas = True
    except ValidationError:
        referencias_validas = False
    incluir('referencias', 'PRBs e ativos relacionados', referencias_validas,
        'Referências mudaram de equipe ou disponibilidade. Replaneje e revise os vínculos.', 'referencias')
    incluir('aprovador', 'Aprovador independente', aprovadores_disponiveis(m).exists(),
        'Não existe aprovador independente elegível. Outra conta de coordenação ou administração deve revisar o plano.')
    pendencias = [i for i in itens if not i['pronto']]
    return dict(versao=m.versao, avaliado_em=agora, itens=itens, pendencias=pendencias, pronto=not pendencias)


def avaliar_autorizacao(m, agora=None):
    """Causas constatáveis da autorização, sem confundi-la com abertura da janela."""
    agora = agora if agora is not None else timezone.now()
    causas = []

    def incluir(codigo, mensagem):
        causas.append(dict(codigo=codigo, mensagem=mensagem))

    if m.estado != APROVADA:
        incluir('situacao', 'A situação atual não é Aprovada.')
    r = m.revisao_atual
    if not r:
        incluir('revisao_indisponivel', 'A revisão atual não está disponível neste registro.')
    else:
        if r.situacao != 'aprovada':
            incluir('revisao_situacao', 'A revisão atual não tem situação Aprovada; consulte o histórico e retorne ao planejamento.')
        metadados = (isinstance(r.plano, dict) and all(c in r.plano for c in (*PLANO, 'equipe_id', 'responsavel_id'))
            and isinstance(r.autores, list) and all(type(pk) is int and pk > 0 for pk in r.autores)
            and type(r.plano.get('equipe_id')) is int
            and (r.plano.get('responsavel_id') is None or type(r.plano.get('responsavel_id')) is int)
            and isinstance(r.referencias, dict))
        if not metadados:
            incluir('metadados', 'Há informações de autorização ausentes ou inválidas neste registro. Não é possível confirmar o plano e a independência históricos.')
        else:
            plano_atual = {c: getattr(m, c).isoformat() if isinstance(getattr(m, c), datetime) else getattr(m, c) for c in PLANO}
            if (any(r.plano.get(c) != v for c, v in plano_atual.items()) or r.plano['equipe_id'] != m.equipe_id
                    or r.plano['responsavel_id'] != m.responsavel_id or r.referencias != referencias(m)):
                incluir('plano_divergente', 'O planejamento ou suas referências divergem da revisão aprovada. Retorne ao planejamento e submeta uma nova revisão.')
        d = DecisaoMudanca.objects.filter(revisao=r, resultado='aprovada').select_related('autor').first()
        if not d:
            incluir('decisao_indisponivel', 'Não há decisão de aprovação disponível para a revisão atual.')
        else:
            if metadados and not independente(d.autor, m, r):
                incluir('independencia', 'A decisão não atende à independência exigida para esta revisão. Retorne ao planejamento.')
            if not (administrador(d.autor) or coordenador(d.autor, m)):
                incluir('aprovador_elegivel', 'O aprovador não atende à elegibilidade atual de coordenação ou administração. Revalide a elegibilidade e retorne ao planejamento.')
    janela = classificar_janela(m, agora)
    if janela == 'indisponivel':
        incluir('janela_indisponivel', 'As informações da janela estão ausentes ou inválidas. Revise o planejamento.')
    elif janela == 'encerrada':
        incluir('janela_encerrada', 'A janela aprovada terminou; a autorização expirou no tempo. Retorne ao planejamento para definir outra janela e submeter uma nova revisão.')
    if not m.equipe.ativa:
        incluir('equipe_inativa', 'A equipe está inativa. A autorização não permite novo início nesta condição.')
    return dict(vigente=not causas, causas=causas, avaliado_em=agora)


def autorizacao_vigente(m, agora=None):
    return bool(avaliar_autorizacao(m, agora)['vigente'])


def classificar_janela(m, agora):
    """Classificação temporal sem consultas ou escrita; instante fornecido pelo chamador."""
    inicio, fim = m.janela_inicio, m.janela_fim
    if not all(isinstance(v, datetime) and timezone.is_aware(v) for v in (inicio, fim, agora)) or fim <= inicio:
        return 'indisponivel'
    return 'futura' if agora < inicio else ('aberta' if agora < fim else 'encerrada')


def filtrar_janela(base, codigo, agora):
    """Equivalente SQL da classificação, antes da agregação e paginação."""
    if not codigo:
        return base
    valida = Q(janela_inicio__isnull=False, janela_fim__isnull=False,
        janela_fim__gt=F('janela_inicio'))
    condicoes = {
        'futura': valida & Q(janela_inicio__gt=agora),
        'aberta': valida & Q(janela_inicio__lte=agora, janela_fim__gt=agora),
        'encerrada': valida & Q(janela_fim__lte=agora),
        'indisponivel': ~valida,
    }
    return base.filter(estado=APROVADA).filter(condicoes[codigo])


def avaliar_inicio(m, *, agora=None, usuarios=None, prbs=None, ativos=None):
    """Condições da mudança; a permissão do leitor é conferida separadamente."""
    agora = agora if agora is not None else timezone.now()
    itens = []

    def incluir(codigo, rotulo, pronto, mensagem):
        itens.append(dict(codigo=codigo, rotulo=rotulo, pronto=bool(pronto), mensagem=mensagem))

    janela = classificar_janela(m, agora)
    incluir('estado', 'Situação aprovada', m.estado == APROVADA, 'A mudança precisa estar Aprovada.')
    autorizacao = avaliar_autorizacao(m, agora)
    incluir('autorizacao', 'Autorização vigente', autorizacao['vigente'],
        ' '.join(c['mensagem'] for c in autorizacao['causas']))
    incluir('janela', 'Janela de execução', janela == 'aberta', 'Inicie somente dentro da janela aprovada.')
    incluir('equipe', 'Equipe ativa', m.equipe.ativa, 'A equipe precisa estar ativa para iniciar.')
    executor = usuarios.get(m.responsavel_id) if usuarios is not None else m.responsavel
    incluir('executor', 'Executor elegível', executor_elegivel(executor, m.equipe),
        'O executor precisa estar ativo e elegível na equipe.')
    refs = referencias(m)
    if prbs is None:
        prbs = {p.pk: p for p in Problema.objects.filter(pk__in=refs['problemas'])}
    if ativos is None:
        ativos = {a.pk: a for a in Ativo.objects.filter(pk__in=[v['ativo_id'] for v in refs['ativos']])}
    try:
        _validar_referencias(m, prbs, ativos)
        validas = True
    except ValidationError:
        validas = False
    incluir('referencias', 'PRBs e ativos relacionados', validas,
        'Referências mudaram de equipe ou disponibilidade. Replaneje e revise os vínculos.')
    pendencias = [i for i in itens if not i['pronto']]
    return dict(versao=m.versao, avaliado_em=agora, janela=janela, autorizacao=autorizacao, itens=itens,
        pendencias=pendencias, pronto=not pendencias)


def requisitos_acao(m, acao):
    """Uma única matriz para orientar o formulário e validar os dados efetivos."""
    campos = ['motivo']
    if acao == 'aprovar' and m.irreversibilidade:
        campos.append('ciencia_irreversibilidade')
    if acao in ('validar', 'concluir', 'falhou'):
        campos.append('relato_execucao')
    if acao in ('concluir', 'revertida', 'falhou'):
        campos.append('validacao')
    if acao in ('concluir', 'revertida'):
        campos.append('resultado_confirmado')
    if acao == 'revertida' or (acao == 'falhou' and m.estado == REVERSAO):
        campos.append('relato_reversao')
    if acao == 'falhou':
        campos.extend(('impacto_residual', 'encaminhamento'))
    return campos


def avaliar_dados_acao(m, acao, dados, *, execucao=None):
    """Não grava nem modifica a execução recebida, inclusive ao reunir erros."""
    erros = {}
    motivo = ''
    try:
        motivo = _texto(dados.get('motivo'), 2000)
    except ValidationError as erro:
        erros.update(erro.message_dict)
    valores = {c: getattr(execucao, c, '') or '' for c in RELATOS}
    if m.estado in EM_EXECUCAO:
        for c in RELATOS:
            if c in dados and dados[c] not in (None, ''):
                try:
                    valores[c] = _texto(dados[c], 4000 if c in ('impacto_residual', 'encaminhamento') else 10000, c)
                except ValidationError as erro:
                    erros.update(erro.message_dict)
    mensagens = {
        'relato_execucao': 'Registre o que foi executado.',
        'validacao': 'Registre a validação efetivamente realizada e seu resultado.',
        'relato_reversao': 'Descreva a reversão realizada.',
        'impacto_residual': 'Registre o impacto residual.',
        'encaminhamento': 'Registre o encaminhamento.',
        'resultado_confirmado': 'Confirme o resultado verificado, sem copiar apenas o plano.',
        'ciencia_irreversibilidade': 'Confirme a ciência da irreversibilidade e da contingência.',
    }
    for campo in requisitos_acao(m, acao):
        if campo == 'motivo' or campo in erros:
            continue
        valor = valores[campo].strip() if campo in RELATOS else dados.get(campo)
        if not valor:
            erros[campo] = [mensagens[campo]]
    return dict(motivo=motivo, relatos=valores, erros=erros,
        mudou_relato=any(valores[c] != (getattr(execucao, c, '') or '') for c in RELATOS))


def _invalidar(m):
    if m.revisao_atual_id and m.revisao_atual.situacao in ('pendente', 'aprovada'):
        r = m.revisao_atual
        r.situacao = 'retirada' if r.situacao == 'pendente' else 'invalidada'
        r.save(update_fields=['situacao'])


def _participar(execucao, u):
    ParticipanteExecucaoMudanca.objects.get_or_create(execucao=execucao, usuario=u)


@transaction.atomic
def transicionar_mudanca(pk, ator, dados, *, com_resultado=False):
    """Retorna Mudanca; com_resultado=True retorna (Mudanca, houve_gravacao).

    O resultado é decidido sob os mesmos bloqueios/validações da transição.
    O retorno padrão preserva os chamadores existentes.
    """
    def retornar(m, mudou=True):
        return (m, mudou) if com_resultado else m

    m, u, equipes, usuarios, prbs, ativos = _bloquear(pk, ator, dados.get('versao_atual'))
    acao = dados.get('acao')
    permissoes_acao = {'aprovar': 'decidir', 'reprovar': 'decidir'}
    operacao = permissoes_acao.get(acao, acao)
    if operacao not in permissoes(u, m):
        raise ValidationError({'acao': 'Escolha uma ação disponível.'})
    _exigir(u, m, operacao)
    e = ExecucaoMudanca.objects.get(mudanca=m) if m.estado in EM_EXECUCAO else None
    avaliacao = avaliar_dados_acao(m, acao, dados, execucao=e)
    if avaliacao['erros']:
        raise ValidationError(avaliacao['erros'])
    motivo = avaliacao['motivo']
    agora = timezone.now()
    if acao == 'submeter':
        prontidao = avaliar_prontidao(m, agora=agora, usuarios=usuarios, prbs=prbs, ativos=ativos)
        if not prontidao['pronto']:
            raise ValidationError([i['mensagem'] for i in prontidao['pendencias']])
        plano = {c: getattr(m, c).isoformat() if c in ('janela_inicio', 'janela_fim') else getattr(m, c) for c in PLANO}
        plano.update(equipe_id=m.equipe_id, equipe_nome=m.equipe.nome, responsavel_id=m.responsavel_id,
            responsavel_nome=usuarios[m.responsavel_id].get_full_name() or usuarios[m.responsavel_id].username)
        r = RevisaoMudanca.objects.create(mudanca=m, numero=m.revisao_numero+1,
            plano=plano, autores=m.autores_plano, referencias=referencias(m), submetido_por=u)
        return retornar(_registrar(m, u, acao, {'estado': APROVACAO, 'revisao_atual_id': r.pk, 'revisao_numero': r.numero}, motivo))
    if acao in ('aprovar', 'reprovar'):
        r = m.revisao_atual
        if not r or r.mudanca_id != m.pk or r.situacao != 'pendente' or DecisaoMudanca.objects.filter(revisao=r).exists():
            raise ConflitoMudanca
        if acao == 'aprovar':
            if not executor_elegivel(usuarios.get(m.responsavel_id), m.equipe):
                raise ValidationError('O executor perdeu a elegibilidade. Retorne ao planejamento.')
            if not m.janela_inicio or m.janela_inicio <= agora:
                raise ValidationError('A janela de aprovação passou. Retorne ao planejamento.')
            _validar_referencias(m, prbs, ativos)
            if m.irreversibilidade and not dados.get('ciencia_irreversibilidade'):
                raise ValidationError({'ciencia_irreversibilidade': 'Confirme a ciência da irreversibilidade e da contingência.'})
        resultado = APROVADA if acao == 'aprovar' else REPROVADA
        DecisaoMudanca.objects.create(revisao=r, autor=u, resultado=resultado, parecer=motivo,
            ciencia_irreversibilidade=bool(dados.get('ciencia_irreversibilidade')))
        r.situacao = resultado
        r.save(update_fields=['situacao'])
        return retornar(_registrar(m, u, acao, {'estado': resultado}, motivo))
    if acao == 'replanejar':
        _invalidar(m)
        return retornar(_registrar(m, u, acao, {'estado': PLANEJAMENTO}, motivo))
    if acao == 'cancelar':
        _invalidar(m)
        return retornar(_registrar(m, u, acao, {'estado': CANCELADA}, motivo))
    if acao == 'assumir':
        return retornar(_registrar(m, u, acao, {'responsavel_id': u.pk, 'autores_plano': _autores(m, u)}, motivo))
    if acao == 'iniciar':
        inicio = avaliar_inicio(m, agora=agora, usuarios=usuarios, prbs=prbs, ativos=ativos)
        if not inicio['pronto']:
            raise ValidationError([i['mensagem'] for i in inicio['pendencias']])
        e = ExecucaoMudanca.objects.create(mudanca=m, revisao=m.revisao_atual, iniciado_por=u, iniciado_em=agora)
        _participar(e, u)
        return retornar(_registrar(m, u, acao, {'estado': EXECUCAO}, motivo))
    if acao == 'relato' and not avaliacao['mudou_relato']:
        return retornar(m, False)
    for c, valor in avaliacao['relatos'].items():
        setattr(e, c, valor)
    destinos = {'validar': VALIDACAO, 'concluir': CONCLUIDA, 'reverter': REVERSAO,
        'revertida': REVERTIDA, 'falhou': FALHOU}
    if acao == 'validar':
        e.fim_execucao = agora
    if acao == 'reverter':
        e.reversao_iniciada_em = agora
        _participar(e, u)
    if acao in ('concluir', 'revertida', 'falhou'):
        e.concluido_em, e.resultado, e.finalizado_por = agora, destinos[acao], u
    e.full_clean()
    e.save()
    return retornar(_registrar(m, u, acao, {'estado': destinos[acao]} if acao != 'relato' else {}, motivo))


@transaction.atomic
def distribuir_mudanca(pk, ator, dados):
    m, u, equipes, usuarios, *_ = _bloquear(pk, ator, dados.get('versao_atual'),
        destino_id=dados['equipe'].pk, responsavel_id=dados['responsavel'].pk if dados.get('responsavel') else None)
    _exigir(u, m, 'distribuir')
    motivo = _texto(dados.get('motivo'), 2000)
    equipe = equipes[dados['equipe'].pk]
    resp = usuarios.get(dados['responsavel'].pk) if dados.get('responsavel') else None
    if not equipe.ativa or (resp and not executor_elegivel(resp, equipe)):
        raise ValidationError('Escolha equipe ativa e executor elegível.')
    if m.estado in EM_EXECUCAO and (equipe.pk != m.equipe_id or not resp):
        raise ValidationError('Durante a execução, mantenha a equipe e informe um executor para a passagem de responsabilidade.')
    resp_id = resp.pk if resp else None
    if (m.equipe_id, m.responsavel_id) == (equipe.pk, resp_id):
        return m, False
    valores = {'equipe_id': equipe.pk, 'responsavel_id': resp_id}
    if m.estado == PLANEJAMENTO:
        valores['autores_plano'] = _autores(m, u)
    else:
        _participar(ExecucaoMudanca.objects.get(mudanca=m), resp)
    return _registrar(m, u, 'responsabilidade', valores, motivo), True


@transaction.atomic
def registrar_nota_mudanca(pk, ator, dados):
    m, u, *_ = _bloquear(pk, ator, dados.get('versao_atual'))
    _exigir(u, m, 'nota')
    texto = _texto(dados.get('texto'), 10000, 'texto')
    m = _registrar(m, u, 'nota')
    NotaMudanca.objects.create(mudanca=m, autor=u, texto=texto, versao=m.versao)
    return m


@transaction.atomic
def vincular_mudanca(pk, ator, dados, tipo, alvo_id, *, remover=False):
    if tipo not in ('problema', 'ativo'):
        raise ValidationError('Tipo de referência inválido.')
    m, u, _, _, prbs, ativos = _bloquear(pk, ator, dados.get('versao_atual'),
        problema_id=alvo_id if tipo == 'problema' else None, ativo_id=alvo_id if tipo == 'ativo' else None)
    _exigir(u, m, 'vincular')
    motivo = _texto(dados.get('motivo'), 2000)
    modelo = VinculoMudancaProblema if tipo == 'problema' else VinculoMudancaAtivo
    chave = {tipo+'_id': alvo_id}
    v = modelo.objects.filter(mudanca=m, **chave).first()
    alvo = (prbs if tipo == 'problema' else ativos).get(alvo_id)
    if not remover and (not alvo or alvo.equipe_id != m.equipe_id or (tipo == 'ativo' and alvo.status == 'baixado')):
        raise ValidationError({'alvo': 'Selecione uma referência disponível da mesma equipe.'})
    if remover and not v:
        raise ValidationError('Vínculo não encontrado nesta mudança.')
    if v and v.vigente == (not remover):
        return m, False
    if not v:
        v = modelo(mudanca=m, **chave)
    v.vigente = not remover
    referencia = {tipo: alvo}
    if tipo == 'ativo':
        if not remover:
            v.patrimonio, v.nome = alvo.patrimonio, alvo.nome
        referencia.update(ativo_patrimonio=v.patrimonio, ativo_nome=v.nome)
    v.full_clean()
    v.save()
    return _registrar(m, u, ('desv_' if remover else 'vinc_')+tipo,
        {'autores_plano': _autores(m, u)}, motivo, **referencia), True
