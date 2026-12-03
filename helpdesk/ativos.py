"""Inventário com escopo por equipe, histórico e alterações transacionais."""
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import F
from django.contrib.auth.models import User
from django.utils import timezone

from .acesso import equipes_acessiveis, integrante_ativo, pode_distribuir
from .audit import registrar
from .estados import FINALIZADOS
from .models import (Ativo, LocalAtivo, Equipe, Chamado, HistoricoAtivo,
                     HistoricoAtivoChamado)

CAMPOS = ('patrimonio', 'nome', 'tipo', 'fabricante', 'modelo', 'numero_serie',
          'status', 'local', 'equipe', 'responsavel', 'observacoes')
ROTULOS = {'patrimonio': 'Patrimônio', 'nome': 'Nome', 'tipo': 'Tipo', 'fabricante': 'Fabricante',
    'modelo': 'Modelo', 'numero_serie': 'Número de série', 'status': 'Situação', 'local': 'Local',
    'equipe': 'Equipe de TI', 'responsavel': 'Responsável pelo uso', 'observacoes': 'Observações internas'}


class ConflitoInventario(Exception):
    pass


def exigir_admin(usuario):
    if not usuario.is_active or not usuario.is_superuser:
        raise PermissionDenied


def ativos_acessiveis(usuario):
    if not usuario.is_active:
        return Ativo.objects.none()
    if usuario.is_superuser:
        return Ativo.objects.all()
    if usuario.is_staff:
        return Ativo.objects.filter(equipe_id__in=equipes_acessiveis(usuario).values('pk'))
    return Ativo.objects.none()


def pode_vincular_ativo(usuario, chamado):
    return (usuario.is_active and chamado.status not in FINALIZADOS and chamado.equipe.ativa
        and (pode_distribuir(usuario, chamado) or (
            chamado.tecnico_id == usuario.pk and integrante_ativo(usuario, chamado.equipe_id))))


def candidatos_ao_vinculo(chamado):
    return Ativo.objects.filter(equipe_id=chamado.equipe_id).exclude(status='baixado')


def nome_usuario(usuario):
    return (usuario.get_full_name() or usuario.username) + ('' if usuario.is_active else ' (Inativo)')


def retrato_ativo(ativo, equipes, locais, usuarios):
    dados = {campo: getattr(ativo, campo) for campo in CAMPOS if campo not in ('equipe', 'local', 'responsavel')}
    dados['tipo'] = ativo.get_tipo_display()
    dados['status'] = ativo.get_status_display()
    dados['equipe'] = {'id': ativo.equipe_id, 'nome': equipes[ativo.equipe_id].nome}
    dados['local'] = {'id': ativo.local_id, 'nome': locais[ativo.local_id].nome}
    dados['responsavel'] = ({'id': ativo.responsavel_id, 'nome': nome_usuario(usuarios[ativo.responsavel_id])}
                            if ativo.responsavel_id else None)
    return dados


@transaction.atomic
def salvar_ativo(autor, dados, ativo_id=None):
    exigir_admin(autor)
    observado = Ativo.objects.get(pk=ativo_id) if ativo_id else None
    novo = {campo: dados[campo] for campo in CAMPOS}
    equipe_id, local_id = novo['equipe'].pk, novo['local'].pk
    equipes_ids = {equipe_id} | ({observado.equipe_id} if observado else set())
    locais_ids = {local_id} | ({observado.local_id} if observado else set())
    equipes = {e.pk: e for e in Equipe.objects.select_for_update().filter(pk__in=equipes_ids).order_by('pk')}
    locais = {l.pk: l for l in LocalAtivo.objects.select_for_update().filter(pk__in=locais_ids).order_by('pk')}
    atual = (Ativo.objects.select_for_update().filter(pk=ativo_id, equipe_id=observado.equipe_id).first()
             if observado else None)
    if observado and (atual is None or atual.versao != dados['versao_atual']):
        raise ConflitoInventario
    if not observado and dados['versao_atual'] != 0:
        raise ConflitoInventario
    if not equipes[equipe_id].ativa and (not atual or atual.equipe_id != equipe_id):
        raise ValidationError({'equipe': 'Escolha uma equipe ativa.'})
    if not locais[local_id].ativo and (not atual or atual.local_id != local_id):
        raise ValidationError({'local': 'Escolha um local ativo.'})
    responsavel_id = novo['responsavel'].pk if novo['responsavel'] else None
    ids = {autor.pk, responsavel_id, atual.responsavel_id if atual else None} - {None}
    # Compartilha a ordem usada nas alterações de usuários, PRBs e mudanças.
    from .user_security import bloquear_administradores
    bloquear_administradores()
    usuarios = {u.pk: u for u in User.objects.select_for_update().filter(pk__in=ids).order_by('pk')}
    exigir_admin(usuarios[autor.pk])
    if responsavel_id and (responsavel_id not in usuarios or (not usuarios[responsavel_id].is_active
            and (not atual or atual.responsavel_id != responsavel_id))):
        raise ValidationError({'responsavel': 'Escolha um usuário ativo.'})
    antes = retrato_ativo(atual, equipes, locais, usuarios) if atual else {}
    ativo = atual or Ativo()
    for campo, valor in novo.items():
        setattr(ativo, campo, valor)
    ativo.preparar_chaves()
    ativo.full_clean()
    depois = retrato_ativo(ativo, equipes, locais, usuarios)
    alteracoes = {campo: {'antes': antes.get(campo), 'depois': valor}
                  for campo, valor in depois.items() if antes.get(campo) != valor}
    if atual and not alteracoes:
        return ativo, False
    agora = timezone.now()
    if atual:
        atributos = {campo: getattr(ativo, campo) for campo in CAMPOS}
        atualizados = Ativo.objects.filter(pk=ativo.pk, versao=dados['versao_atual']).update(
            **atributos, patrimonio_chave=ativo.patrimonio_chave, busca_chave=ativo.busca_chave,
            atualizado_em=agora, versao=F('versao')+1)
        if not atualizados:
            raise ConflitoInventario
        ativo.versao += 1
        ativo.atualizado_em = agora
    else:
        ativo.save()
    HistoricoAtivo.objects.create(ativo=ativo, autor=autor, versao=ativo.versao,
        motivo=dados.get('motivo') or 'Cadastro inicial.', alteracoes=alteracoes)
    registrar('helpdesk.ativo', ativo.pk, 'alterado' if atual else 'criado',
              {campo: {'alterado': True} for campo in alteracoes})
    return ativo, True


@transaction.atomic
def alterar_vinculo(chamado, autor, dados):
    # Mesma ordem de bloqueios do atendimento: equipe, chamado e ativo.
    equipe = Equipe.objects.select_for_update().get(pk=chamado.equipe_id)
    atual = Chamado.objects.select_for_update().filter(pk=chamado.pk, equipe_id=equipe.pk).first()
    if atual is None or any(getattr(atual, campo) != dados[campo] for campo in
            ('versao_status', 'versao_atribuicao', 'versao_ativo')):
        raise ConflitoInventario
    atual.equipe = equipe
    alvo_id = dados['ativo'].pk if dados['ativo'] else None
    alvo = Ativo.objects.select_for_update().filter(pk=alvo_id).first() if alvo_id else None
    autor = User.objects.select_for_update().get(pk=autor.pk)
    if not pode_vincular_ativo(autor, atual):
        raise PermissionDenied
    if alvo_id and (not alvo or alvo.equipe_id != atual.equipe_id or alvo.status == 'baixado'):
        raise ValidationError({'ativo': 'O ativo mudou de equipe ou foi baixado. Escolha um ativo disponível.'})
    if atual.ativo_id == alvo_id:
        return False
    antigo_id = atual.ativo_id
    anterior = f'{atual.ativo_patrimonio} — {atual.ativo_nome}' if antigo_id else ''
    valores = {'ativo_id': alvo_id, 'ativo_patrimonio': alvo.patrimonio if alvo else '',
               'ativo_nome': alvo.nome if alvo else ''}
    qtd = Chamado.objects.filter(pk=atual.pk, versao_status=dados['versao_status'],
        versao_atribuicao=dados['versao_atribuicao'], versao_ativo=dados['versao_ativo']).update(
            **valores, versao_ativo=F('versao_ativo')+1)
    if not qtd:
        raise ConflitoInventario
    HistoricoAtivoChamado.objects.create(chamado=atual, autor=autor, versao=atual.versao_ativo+1,
        ativo_anterior_id=antigo_id, ativo_novo_id=alvo_id, anterior=anterior,
        novo=f'{alvo.patrimonio} — {alvo.nome}' if alvo else '', motivo=dados['motivo'])
    registrar('helpdesk.chamado', atual.pk, 'ativo_vinculado', {'ativo': {'alterado': True}})
    return True
