"""Apresentação autorizada do rascunho; não altera plano, versão ou histórico."""
from copy import copy
from datetime import datetime

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .mudancas import PLANO
from .revisao_mudancas import FUSO


def _valor(campo, bruto):
    # Valida o mesmo contrato do campo, mas compara o texto recebido literalmente.
    campo.clean(bruto)
    literal = copy(campo)
    if isinstance(literal, forms.CharField):
        literal.strip = False
    valor = literal.clean(bruto)
    if isinstance(valor, datetime):
        if not timezone.is_aware(valor):
            raise ValidationError('Instante indisponível.')
        texto = valor.astimezone(FUSO).strftime('%d/%m/%Y %H:%M:%S %z')
    elif valor in ('', None):
        texto = 'Não informado'
    elif isinstance(campo, forms.ChoiceField):
        texto = dict(campo.choices).get(valor, 'Não informado')
    else:
        texto = valor if valor not in ('', None) else 'Não informado'
    return valor if valor != '' else None, texto


def comparar_rascunho(form, salvo):
    linhas = []
    for nome in PLANO:
        if nome not in form.fields:
            continue
        campo, chave = form.fields[nome], form.add_prefix(nome)
        situacao, enviado, atual = 'indisponivel', 'Consulte o valor bruto no formulário.', 'Valor indisponível.'
        a = b = None
        recebido_valido = salvo_valido = False
        try:
            if chave not in form.data or (hasattr(form.data, 'getlist') and len(form.data.getlist(chave)) != 1):
                raise ValidationError('Campo ausente ou ambíguo.')
            a, enviado = _valor(campo, form.data[chave])
            recebido_valido = True
        except (ValidationError, ValueError, TypeError, OverflowError):
            pass
        try:
            b, atual = _valor(campo, getattr(salvo, nome))
            salvo_valido = True
        except (ValidationError, ValueError, TypeError, OverflowError):
            pass
        if recebido_valido and salvo_valido:
            situacao = 'igual' if a == b else 'diferente'
        linhas.append(dict(campo=nome, destino=form[nome].id_for_label, rotulo=campo.label,
            enviado=enviado, salvo=atual, situacao=situacao,
            estado={'igual': 'Igual', 'diferente': 'Diferente', 'indisponivel': 'Comparação indisponível'}[situacao]))
    return dict(linhas=linhas, diferentes=sum(l['situacao'] == 'diferente' for l in linhas),
        iguais=sum(l['situacao'] == 'igual' for l in linhas),
        indisponiveis=sum(l['situacao'] == 'indisponivel' for l in linhas))
