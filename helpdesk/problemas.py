"""Serviços transacionais de PRBs. Nenhuma ação altera o atendimento vinculado."""
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .acesso import equipes_acessiveis, integrante_ativo, chamados_com_acesso_interno
from .ativos import ativos_acessiveis
from .audit import registrar
from .estados_problemas import (ABERTO, INVESTIGACAO, TRATAMENTO, RESOLVIDO,
    ENCERRADO, CANCELADO, TERMINAIS, EM_TRABALHO)
from .models import (Problema, Equipe, IntegranteEquipe, Chamado, Ativo,
    EventoProblema, NotaProblema, CicloProblema, VinculoProblemaChamado, VinculoProblemaAtivo)
from .user_security import bloquear_administradores

CADASTRO = ('titulo', 'descricao', 'sintoma', 'impacto', 'prioridade')
INVESTIGACAO_CAMPOS = ('diagnostico', 'contorno', 'causa_raiz', 'causa_confirmada', 'solucao', 'validacao')
ROTULOS = {'titulo': 'Título', 'descricao': 'Descrição', 'sintoma': 'Sintoma', 'impacto': 'Impacto',
    'prioridade': 'Prioridade', 'diagnostico': 'Diagnóstico', 'contorno': 'Contorno',
    'causa_raiz': 'Causa raiz', 'causa_confirmada': 'Causa confirmada', 'solucao': 'Solução definitiva',
    'validacao': 'Validação da solução', 'equipe': 'Equipe', 'responsavel': 'Responsável técnico',
    'estado': 'Situação', 'ciclo_atual': 'Ciclo'}
ACOES = {'criado': 'Cadastro', 'editado': 'Cadastro alterado', 'investigacao': 'Investigação atualizada',
    'nota': 'Nota interna', 'atribuido': 'Responsabilidade alterada', 'transferido': 'Equipe alterada',
    'assumido': 'Problema assumido', 'iniciado': 'Investigação iniciada', 'tratamento': 'Tratamento iniciado',
    'retomado': 'Investigação retomada', 'resolvido': 'Problema resolvido', 'encerrado': 'Encerramento aceito',
    'cancelado': 'Problema cancelado', 'reaberto': 'Novo ciclo iniciado',
    'vinc_chamado': 'Chamado relacionado', 'desv_chamado': 'Chamado desvinculado',
    'vinc_ativo': 'Ativo relacionado', 'desv_ativo': 'Ativo desvinculado'}


class ConflitoProblema(Exception):
    """Versão ou equipe mudou desde a apresentação da página."""


def problemas_acessiveis(usuario):
    if not usuario.is_active:
        return Problema.objects.none()
    if usuario.is_superuser:
        return Problema.objects.all()
    if usuario.is_staff:
        return Problema.objects.filter(equipe_id__in=equipes_acessiveis(usuario).values('pk'))
    return Problema.objects.none()


def coordenador(usuario, problema):
    return usuario.is_active and usuario.is_staff and IntegranteEquipe.objects.filter(
        equipe_id=problema.equipe_id, equipe__ativa=True, usuario_id=usuario.pk, coordenador=True).exists()


def permissoes(usuario, problema):
    acesso = usuario.is_active and (usuario.is_superuser or integrante_ativo(usuario, problema.equipe_id))
    admin = acesso and usuario.is_superuser
    coord = acesso and coordenador(usuario, problema)
    responsavel = acesso and problema.responsavel_id == usuario.pk and integrante_ativo(usuario, problema.equipe_id)
    trabalho = problema.estado in EM_TRABALHO
    return {'consultar': acesso, 'editar': trabalho and (admin or coord or responsavel),
        'investigar': trabalho and (admin or responsavel),
        'nota': acesso and problema.estado not in TERMINAIS,
        'distribuir': problema.estado not in TERMINAIS and (admin or coord),
        'vincular': problema.estado not in TERMINAIS and (admin or coord or responsavel),
        'assumir': trabalho and acesso and not problema.responsavel_id and integrante_ativo(usuario, problema.equipe_id),
        'encerrar': problema.estado == RESOLVIDO and (admin or coord),
        'cancelar': trabalho and (admin or coord or responsavel),
        'reabrir': problema.estado in (RESOLVIDO, ENCERRADO, CANCELADO) and (admin or coord or responsavel)}


def _exigir(usuario, problema, operacao):
    if not permissoes(usuario, problema)[operacao]:
        raise PermissionDenied


def _texto(valor, limite, campo='motivo', obrigatorio=True):
    valor = valor.strip() if isinstance(valor, str) else ''
    if (obrigatorio and not valor) or len(valor) > limite:
        raise ValidationError({campo: f'Preencha um texto de até {limite} caracteres.'})
    return valor


def _usuarios_bloqueados(ids):
    # Compatível com a edição de usuários: administradores ativos primeiro,
    # depois os demais usuários em ordem de PK. Nunca adquirir equipes aqui.
    bloquear_administradores()
    return {u.pk: u for u in User.objects.select_for_update().filter(pk__in=set(ids)-{None}).order_by('pk')}


def _tecnico_elegivel(usuario, equipe):
    return usuario and usuario.is_active and usuario.is_staff and equipe.ativa and IntegranteEquipe.objects.filter(
        equipe_id=equipe.pk, usuario_id=usuario.pk).exists()


def _bloquear(autor, problema_id, versao, *, destino_id=None, responsavel_id=None,
        chamado_id=None, ativo_id=None, incluir_triagem=False):
    observado = Problema.objects.filter(pk=problema_id).values('equipe_id').first()
    if not observado:
        raise PermissionDenied
    chamado_observado = Chamado.objects.filter(pk=chamado_id).values('equipe_id').first() if chamado_id else None
    ativo_observado = Ativo.objects.filter(pk=ativo_id).values('equipe_id').first() if ativo_id else None
    triagem_id = Equipe.objects.filter(triagem_padrao=True, ativa=True).values_list('pk', flat=True).first() if incluir_triagem else None
    ids = {observado['equipe_id'], destino_id, triagem_id,
        chamado_observado['equipe_id'] if chamado_observado else None,
        ativo_observado['equipe_id'] if ativo_observado else None} - {None}
    equipes = {e.pk: e for e in Equipe.objects.select_for_update().filter(pk__in=ids).order_by('pk')}
    problema = Problema.objects.select_for_update().filter(pk=problema_id, equipe_id=observado['equipe_id']).first()
    if not problema or problema.versao != versao:
        raise ConflitoProblema
    problema.equipe = equipes[problema.equipe_id]
    chamado = Chamado.objects.select_for_update().filter(pk=chamado_id).first() if chamado_id else None
    ativo = Ativo.objects.select_for_update().filter(pk=ativo_id).first() if ativo_id else None
    if chamado and (not chamado_observado or chamado.equipe_id != chamado_observado['equipe_id']):
        raise ConflitoProblema
    if ativo and (not ativo_observado or ativo.equipe_id != ativo_observado['equipe_id']):
        raise ConflitoProblema
    usuarios = _usuarios_bloqueados({autor.pk, problema.responsavel_id, responsavel_id})
    usuario = usuarios.get(autor.pk)
    if not usuario or not permissoes(usuario, problema)['consultar']:
        raise PermissionDenied
    return problema, usuario, equipes, usuarios, chamado, ativo, triagem_id


def _registrar(problema, autor, acao, valores, motivo='', **referencia):
    historico = {campo: {'alterado': True} for campo in valores}
    for campo in ('estado', 'equipe_id', 'responsavel_id', 'ciclo_atual'):
        if campo not in valores:
            continue
        def rotulo(valor):
            if campo == 'estado':
                return dict(problema._meta.get_field('estado').choices).get(valor, valor)
            if campo == 'equipe_id':
                return Equipe.objects.get(pk=valor).nome
            if campo == 'responsavel_id':
                usuario = User.objects.filter(pk=valor).first() if valor else None
                return (usuario.get_full_name() or usuario.username) if usuario else 'Sem responsável'
            return valor
        historico[campo] = {'antes': rotulo(getattr(problema, campo)), 'depois': rotulo(valores[campo])}
    for campo, valor in valores.items():
        setattr(problema, campo, valor)
    problema.full_clean()
    agora = timezone.now()
    if not Problema.objects.filter(pk=problema.pk, versao=problema.versao).update(
            **valores, atualizado_em=agora, versao=F('versao')+1):
        raise ConflitoProblema
    problema.versao += 1
    problema.atualizado_em = agora
    EventoProblema.objects.create(problema=problema, autor=autor, versao=problema.versao,
        acao=acao, motivo=motivo, alteracoes=historico, **referencia)
    registrar('helpdesk.problema', problema.pk, acao, {campo: {'alterado': True} for campo in valores})
    return problema


@transaction.atomic
def criar_problema(autor, dados):
    equipe = Equipe.objects.select_for_update().get(pk=dados['equipe'].pk)
    responsavel_id = dados['responsavel'].pk if dados.get('responsavel') else None
    usuarios = _usuarios_bloqueados({autor.pk, responsavel_id})
    usuario = usuarios.get(autor.pk)
    if not usuario or not usuario.is_active or not (usuario.is_superuser or integrante_ativo(usuario, equipe.pk)):
        raise PermissionDenied
    if not equipe.ativa:
        raise ValidationError({'equipe': 'Escolha uma equipe ativa.'})
    if dados.get('versao_atual') != 0:
        raise ConflitoProblema
    if responsavel_id and not _tecnico_elegivel(usuarios.get(responsavel_id), equipe):
        raise ValidationError({'responsavel': 'Escolha um técnico ativo da equipe.'})
    problema = Problema(**{c: dados[c] for c in CADASTRO}, equipe=equipe,
        responsavel_id=responsavel_id, criado_por=usuario)
    problema.full_clean()
    problema.save()
    EventoProblema.objects.create(problema=problema, autor=usuario, acao='criado', versao=problema.versao)
    registrar('helpdesk.problema', problema.pk, 'criado', {'cadastro': {'alterado': True}})
    return problema


@transaction.atomic
def editar_problema(problema_id, autor, dados, *, investigacao=False):
    problema, usuario, *_ = _bloquear(autor, problema_id, dados['versao_atual'])
    _exigir(usuario, problema, 'investigar' if investigacao else 'editar')
    campos = INVESTIGACAO_CAMPOS if investigacao else CADASTRO
    valores = {c: dados[c].strip() if isinstance(dados[c], str) else dados[c] for c in campos}
    valores = {c: v for c, v in valores.items() if getattr(problema, c) != v}
    if not valores:
        return problema, False
    return _registrar(problema, usuario, 'investigacao' if investigacao else 'editado', valores), True


@transaction.atomic
def registrar_nota(problema_id, autor, dados):
    problema, usuario, *_ = _bloquear(autor, problema_id, dados['versao_atual'])
    _exigir(usuario, problema, 'nota')
    texto = _texto(dados['texto'], 10000, 'texto')
    _registrar(problema, usuario, 'nota', {})
    NotaProblema.objects.create(problema=problema, autor=usuario, texto=texto, versao=problema.versao)
    return problema


@transaction.atomic
def distribuir_problema(problema_id, autor, dados, *, assumir=False):
    destino_id = dados['equipe'].pk if dados.get('equipe') else None
    responsavel_id = autor.pk if assumir else dados['responsavel'].pk if dados.get('responsavel') else None
    problema, usuario, equipes, usuarios, *_ = _bloquear(autor, problema_id, dados['versao_atual'],
        destino_id=destino_id, responsavel_id=responsavel_id)
    _exigir(usuario, problema, 'assumir' if assumir else 'distribuir')
    motivo = _texto(dados.get('motivo'), 500)
    destino = equipes.get(destino_id or problema.equipe_id)
    if not destino or not destino.ativa:
        raise ValidationError({'equipe': 'Escolha uma equipe ativa.'})
    if responsavel_id and not _tecnico_elegivel(usuarios.get(responsavel_id), destino):
        raise ValidationError({'responsavel': 'Escolha um técnico ativo da equipe de destino.'})
    valores = {}
    if destino.pk != problema.equipe_id:
        valores['equipe_id'] = destino.pk
    if responsavel_id != problema.responsavel_id:
        valores['responsavel_id'] = responsavel_id
    if assumir and problema.estado == ABERTO:
        valores['estado'] = INVESTIGACAO
    if not valores:
        return problema, False
    acao = 'assumido' if assumir else 'transferido' if 'equipe_id' in valores else 'atribuido'
    return _registrar(problema, usuario, acao, valores, motivo), True


def _resultado(problema, autor, resultado, motivo):
    referencias = {'chamados': list(problema.vinculos_chamados.filter(ativo=True).order_by('chamado_id').values_list('chamado_id', flat=True)),
        'ativos': list(problema.vinculos_ativos.filter(vigente=True).order_by('ativo_id').values('ativo_id', 'patrimonio', 'nome'))}
    CicloProblema.objects.create(problema=problema, numero=problema.ciclo_atual,
        resultado=resultado, equipe=problema.equipe, equipe_nome=problema.equipe.nome,
        autor=autor, autor_nome=autor.get_full_name() or autor.username,
        prioridade=problema.prioridade, sintoma=problema.sintoma, impacto=problema.impacto,
        iniciado_em=problema.ciclo_iniciado_em, concluido_em=problema.concluido_em,
        motivo=motivo, referencias=referencias, **{c: getattr(problema, c) for c in INVESTIGACAO_CAMPOS})


@transaction.atomic
def transicionar_problema(problema_id, autor, dados):
    destino = dados['destino']
    problema, usuario, equipes, usuarios, _, _, triagem_id = _bloquear(autor, problema_id,
        dados['versao_atual'], incluir_triagem=destino == 'reabrir')
    motivo = _texto(dados.get('motivo'), 2000 if destino == ENCERRADO else 500)
    valores = {}
    acao = destino
    if destino == INVESTIGACAO and problema.estado in (ABERTO, TRATAMENTO):
        _exigir(usuario, problema, 'investigar')
        acao = 'iniciado' if problema.estado == ABERTO else 'retomado'
    elif destino == TRATAMENTO and problema.estado == INVESTIGACAO:
        _exigir(usuario, problema, 'investigar')
        if not problema.diagnostico.strip():
            raise ValidationError('Registre o diagnóstico antes de iniciar o tratamento.')
    elif destino == RESOLVIDO and problema.estado in (INVESTIGACAO, TRATAMENTO):
        _exigir(usuario, problema, 'investigar')
        if not problema.causa_confirmada or any(not getattr(problema, c).strip() for c in ('diagnostico', 'causa_raiz', 'solucao', 'validacao')):
            raise ValidationError('A resolução exige diagnóstico, causa confirmada, causa raiz, solução e validação.')
        valores['concluido_em'] = timezone.now()
    elif destino == ENCERRADO:
        _exigir(usuario, problema, 'encerrar')
        valores['encerrado_em'] = timezone.now()
    elif destino == CANCELADO:
        _exigir(usuario, problema, 'cancelar')
        valores['concluido_em'] = timezone.now()
    elif destino == 'reabrir':
        _exigir(usuario, problema, 'reabrir')
        if not problema.equipe.ativa:
            triagem = equipes.get(triagem_id)
            if not usuario.is_superuser or not triagem or not triagem.ativa:
                raise ValidationError('É necessária uma equipe de triagem ativa para reabrir este problema.')
            valores.update(equipe_id=triagem.pk, responsavel_id=None)
        elif not _tecnico_elegivel(usuarios.get(problema.responsavel_id), problema.equipe):
            valores['responsavel_id'] = None
        valores.update({c: False if c == 'causa_confirmada' else '' for c in INVESTIGACAO_CAMPOS})
        valores.update(ciclo_atual=problema.ciclo_atual+1, ciclo_iniciado_em=timezone.now(), concluido_em=None, encerrado_em=None)
        destino, acao = INVESTIGACAO, 'reaberto'
    else:
        raise ValidationError('Esta transição não é permitida para a situação atual.')
    valores['estado'] = destino
    _registrar(problema, usuario, acao, valores, motivo)
    if destino in (RESOLVIDO, CANCELADO):
        _resultado(problema, usuario, destino, motivo if destino == CANCELADO else '')
    return problema


@transaction.atomic
def vincular_problema(problema_id, autor, dados, tipo, alvo_id, *, ativar=True):
    if tipo not in ('chamado', 'ativo'):
        raise ValidationError('Tipo de vínculo inválido.')
    kwargs = {'chamado_id' if tipo == 'chamado' else 'ativo_id': alvo_id}
    problema, usuario, _, _, chamado, ativo, _ = _bloquear(autor, problema_id, dados['versao_atual'], **kwargs)
    _exigir(usuario, problema, 'vincular')
    motivo = _texto(dados.get('motivo'), 500)
    alvo = chamado if tipo == 'chamado' else ativo
    if not alvo:
        raise ValidationError({'alvo': 'Referência indisponível.'})
    if ativar and (alvo.equipe_id != problema.equipe_id or not problema.equipe.ativa or
            (tipo == 'chamado' and not chamados_com_acesso_interno(usuario).filter(pk=alvo.pk).exists()) or
            (tipo == 'ativo' and (ativo.status == 'baixado' or not ativos_acessiveis(usuario).filter(pk=alvo.pk).exists()))):
        raise ValidationError({'alvo': 'Escolha uma referência acessível e disponível da mesma equipe.'})
    model = VinculoProblemaChamado if tipo == 'chamado' else VinculoProblemaAtivo
    campo = 'ativo' if tipo == 'chamado' else 'vigente'
    vinculo = model.objects.filter(problema=problema, **{tipo: alvo}).first()
    if (vinculo and getattr(vinculo, campo) == ativar) or (not vinculo and not ativar):
        return problema, False
    if not vinculo:
        vinculo = model(problema=problema, **{tipo: alvo})
    setattr(vinculo, campo, ativar)
    if tipo == 'ativo' and ativar:
        vinculo.patrimonio, vinculo.nome = ativo.patrimonio, ativo.nome
    vinculo.atualizado_em = timezone.now()
    vinculo.save()
    referencia = {tipo: alvo}
    if tipo == 'ativo':
        referencia.update(ativo_patrimonio=vinculo.patrimonio, ativo_nome=vinculo.nome)
    _registrar(problema, usuario, ('vinc_' if ativar else 'desv_')+tipo, {}, motivo, **referencia)
    return problema, True
