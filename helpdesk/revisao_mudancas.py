"""Comparação somente de leitura dos valores capturados em duas revisões."""
from datetime import datetime, timezone as dt_timezone
from zoneinfo import ZoneInfo

from .estados_mudancas import RISCOS
from .models import Mudanca, RevisaoMudanca
from .mudancas import PLANO

FUSO = ZoneInfo('America/Sao_Paulo')


def contexto_revisao(revisao):
    """Metadados existentes, separados dos snapshots e da autorização vigente."""
    def data(valor):
        if not isinstance(valor, datetime) or valor.utcoffset() is None:
            return 'Data não disponível neste registro.'
        try:
            return valor.astimezone(FUSO).strftime('%d/%m/%Y %H:%M:%S %z')
        except (ValueError, OverflowError):
            return 'Data não disponível neste registro.'

    def autor(usuario):
        if usuario is None:
            return 'Autor não disponível neste registro.'
        return usuario.get_full_name() or usuario.username

    decisao = getattr(revisao, 'decisao', None)
    contexto = dict(numero=revisao.numero,
        situacao=dict(RevisaoMudanca.SITUACOES).get(revisao.situacao, 'Situação não disponível neste registro.'),
        submetido_em=data(getattr(revisao, 'submetido_em', None)),
        submetido_por=autor(getattr(revisao, 'submetido_por', None)), decisao=None)
    if decisao:
        ciencia = getattr(decisao, 'ciencia_irreversibilidade', None)
        contexto['decisao'] = dict(
            resultado={'aprovada': 'Aprovada', 'reprovada': 'Reprovada'}.get(getattr(decisao, 'resultado', None), 'Resultado não disponível neste registro.'),
            autor=autor(getattr(decisao, 'autor', None)), criado_em=data(getattr(decisao, 'criado_em', None)),
            parecer=getattr(decisao, 'parecer', None) if isinstance(getattr(decisao, 'parecer', None), str) and decisao.parecer else 'Parecer não disponível neste registro.',
            ciencia='Registrada' if ciencia is True else ('Não registrada' if ciencia is False else 'Não disponível neste registro.'))
    return contexto


def _valor(plano, campo):
    if campo not in plano:
        return dict(texto='Campo não registrado na revisão.', disponivel=False, valor=None)
    valor = plano[campo]
    if valor is None or valor == '':
        return dict(texto='Não informado', disponivel=True, valor=None)
    if campo in ('janela_inicio', 'janela_fim'):
        try:
            data = datetime.fromisoformat(valor) if isinstance(valor, str) else valor
            if not isinstance(data, datetime) or data.utcoffset() is None:
                raise ValueError
            return dict(texto=data.astimezone(FUSO).strftime('%d/%m/%Y %H:%M:%S %z'),
                disponivel=True, valor=data.astimezone(dt_timezone.utc))
        except (ValueError, TypeError, OverflowError):
            return dict(texto='Data não disponível neste registro.', disponivel=False, valor=None)
    if not isinstance(valor, str) or len(valor) > Mudanca._meta.get_field(campo).max_length:
        return dict(texto='Valor não disponível neste registro.', disponivel=False, valor=None)
    if campo == 'risco':
        if valor not in dict(RISCOS):
            return dict(texto='Risco não reconhecido neste registro.', disponivel=False, valor=None)
        return dict(texto=dict(RISCOS)[valor], disponivel=True, valor=valor)
    return dict(texto=valor, disponivel=True, valor=valor)


def _pessoa_ou_equipe(plano, tipo):
    nome = plano.get(tipo + '_nome')
    pk = plano.get(tipo + '_id')
    if not isinstance(nome, str) or not nome or len(nome) > 400:
        return dict(texto='Nome não registrado na revisão.', disponivel=False, valor=None)
    return dict(texto=nome, disponivel=type(pk) is int and pk > 0, valor=(pk, nome))


def campos_plano_revisao(valores):
    plano = valores if isinstance(valores, dict) else {}
    return [(Mudanca._meta.get_field(c).verbose_name.capitalize(), _valor(plano, c)['texto']) for c in PLANO]


def comparar_revisoes(a, b):
    pa = a.plano if isinstance(a.plano, dict) else {}
    pb = b.plano if isinstance(b.plano, dict) else {}
    linhas = []
    for campo in (*PLANO, 'equipe', 'responsavel'):
        if campo in ('equipe', 'responsavel'):
            va, vb = _pessoa_ou_equipe(pa, campo), _pessoa_ou_equipe(pb, campo)
            rotulo = 'Equipe da revisão' if campo == 'equipe' else 'Executor previsto'
        else:
            va, vb = _valor(pa, campo), _valor(pb, campo)
            rotulo = Mudanca._meta.get_field(campo).verbose_name.capitalize()
        situacao = ('igual' if va['valor'] == vb['valor'] else 'alterado') if va['disponivel'] and vb['disponivel'] else 'indisponivel'
        linhas.append(dict(campo=campo, rotulo=rotulo, a=va['texto'], b=vb['texto'], situacao=situacao))
    return dict(linhas=linhas, alterados=sum(l['situacao'] == 'alterado' for l in linhas),
        iguais=sum(l['situacao'] == 'igual' for l in linhas),
        indisponiveis=sum(l['situacao'] == 'indisponivel' for l in linhas), mesma_revisao=a.pk == b.pk)
