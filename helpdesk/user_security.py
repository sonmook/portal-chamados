from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Chamado, Problema, Mudanca, IntegranteEquipe
from .estados_problemas import PENDENTES
from .estados_mudancas import PENDENTES as MUDANCAS_PENDENTES


def validar_pendencias(pk, ativo, staff):
    if pk and not (ativo and staff) and Mudanca.objects.filter(responsavel_id=pk, estado__in=MUDANCAS_PENDENTES).exists():
        raise ValidationError('Redistribua as mudanças pendentes antes de desativar ou retirar o acesso de técnico.')
    if pk and not (ativo and staff) and Problema.objects.filter(responsavel_id=pk, estado__in=PENDENTES).exists():
        raise ValidationError('Redistribua os problemas/PRBs pendentes antes de desativar ou retirar o acesso de técnico.')
    if pk and not (ativo and staff) and Chamado.objects.filter(tecnico_id=pk).exclude(
        status__in=('Resolvido', 'Fechado')
    ).exists():
        raise ValidationError('Redistribua os chamados pendentes antes de desativar ou retirar o acesso de técnico.')


def bloquear_administradores():
    # Chamado dentro de uma transação antes de alterações administrativas.
    list(User.objects.select_for_update().filter(
        is_active=True, is_staff=True, is_superuser=True,
    ).order_by('pk'))


def validar_administrador(pk, ativo, staff, superuser):
    if pk and ativo and staff and not superuser and Mudanca.objects.filter(responsavel_id=pk,
            estado__in=MUDANCAS_PENDENTES).exclude(equipe_id__in=IntegranteEquipe.objects.filter(
                usuario_id=pk, equipe__ativa=True).values('equipe_id')).exists():
        raise ValidationError('Redistribua as mudanças pendentes antes de retirar o acesso de administrador deste executor.')
    era_admin = User.objects.filter(pk=pk, is_active=True, is_staff=True, is_superuser=True).exists()
    if era_admin and not (ativo and staff and superuser):
        if not User.objects.filter(is_active=True, is_staff=True, is_superuser=True).exclude(pk=pk).exists():
            raise ValidationError("É necessário manter pelo menos um administrador ativo.")
