from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied

from .models import Ativo, LocalAtivo, HistoricoAtivo, HistoricoAtivoChamado
from .models import (Problema, NotaProblema, EventoProblema, CicloProblema,
    VinculoProblemaChamado, VinculoProblemaAtivo)
from .models import CategoriaFechamento, Chamado, Comentario, RegistroAuditoria, Equipe, IntegranteEquipe, RegraEncaminhamento, RegraConquista, Conquista, ResolucaoConquista, PlanoConquista, Notificacao, HistoricoStatus, CicloAtendimento
from .encaminhamento import criar_chamado_encaminhado
from .user_security import bloquear_administradores, validar_administrador, validar_pendencias
from .acesso import chamados_acessiveis, comentarios_acessiveis, pode_ver_notas


class UsuarioProtegidoForm(UserChangeForm):
    def clean(self):
        dados = super().clean()
        bloquear_administradores()
        if self.instance.pk:
            User.objects.select_for_update().get(pk=self.instance.pk)
        validar_administrador(
            self.instance.pk, dados.get('is_active', False),
            dados.get('is_staff', False), dados.get('is_superuser', False),
        )
        validar_pendencias(self.instance.pk, dados.get('is_active', False), dados.get('is_staff', False))
        return dados


class UsuarioProtegidoAdmin(UserAdmin):
    form = UsuarioProtegidoForm

    def has_delete_permission(self, request, obj=None):
        if obj and obj.is_active and obj.is_staff and obj.is_superuser:
            return False
        return super().has_delete_permission(request, obj)

    def delete_queryset(self, request, queryset):
        if queryset.filter(is_active=True, is_staff=True, is_superuser=True).exists():
            raise PermissionDenied('Rebaixe o administrador antes de excluir sua conta.')
        super().delete_queryset(request, queryset)





@admin.register(Chamado)
class ChamadoAdmin(admin.ModelAdmin):
    readonly_fields = ('ativo', 'ativo_patrimonio', 'ativo_nome', 'versao_ativo', 'status', 'versao_status', 'ciclo_atual', 'ciclo_iniciado_em', 'data_vencimento', 'espera_desde', 'motivo_espera', 'tecnico', 'equipe', 'versao_atribuicao', 'data_criacao', 'data_atualizacao', 'ultima_interacao_em', 'data_fechamento', 'fechado_por')

    def get_queryset(self, request):
        return super().get_queryset(request).filter(pk__in=chamados_acessiveis(request.user).values('pk'))

    def get_fields(self, request, obj=None):
        campos = super().get_fields(request, obj)
        if request.user.is_superuser:
            return campos
        # O FK mostra o cadastro atual. Somente snapshots podem aparecer à TI
        # sem abrir dados de um equipamento já movido para outra equipe.
        ocultos = {'ativo'}
        if obj is None or not pode_ver_notas(request.user, obj):
            ocultos |= {'ativo_patrimonio', 'ativo_nome', 'versao_ativo'}
        return [campo for campo in campos if campo not in ocultos]

    def has_add_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        if not request.user.is_superuser:
            return False
        if obj and obj.status in ('Resolvido', 'Fechado'):
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        if not change:
            criar_chamado_encaminhado(obj)
            return
        if change:
            atual = Chamado.objects.select_for_update().get(pk=obj.pk)
            if atual.status in ('Resolvido', 'Fechado'):
                raise PermissionDenied
            # Campos controlados pelo atendimento não podem voltar a valores de uma tela antiga do admin.
            for campo in ('ativo_id', 'ativo_patrimonio', 'ativo_nome', 'versao_ativo', 'equipe_id', 'tecnico_id', 'versao_atribuicao', 'status', 'versao_status',
                    'espera_desde', 'motivo_espera', 'fechado_por_id', 'data_fechamento',
                    'ciclo_atual', 'ciclo_iniciado_em', 'data_vencimento'):
                setattr(obj, campo, getattr(atual, campo))
        super().save_model(request, obj, form, change)

    def delete_queryset(self, request, queryset):
        raise PermissionDenied


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ('chamado', 'autor', 'interna', 'data_criacao')
    list_select_related = ('chamado', 'autor')
    readonly_fields = ('interna',)

    def get_queryset(self, request):
        return super().get_queryset(request).filter(pk__in=comentarios_acessiveis(request.user).values('pk'))

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def delete_queryset(self, request, queryset):
        raise PermissionDenied


@admin.register(RegistroAuditoria)
class RegistroAuditoriaAdmin(admin.ModelAdmin):
    list_display = ('criado_em', 'ator', 'origem', 'objeto', 'objeto_id', 'acao')
    list_filter = ('origem', 'objeto', 'acao')
    search_fields = ('=objeto_id',)

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def delete_queryset(self, request, queryset):
        raise PermissionDenied


admin.site.unregister(User)
admin.site.register(User, UsuarioProtegidoAdmin)


class ConsultaEquipeAdmin(admin.ModelAdmin):
    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def delete_queryset(self, request, queryset):
        raise PermissionDenied


@admin.register(Equipe)
class EquipeAdmin(ConsultaEquipeAdmin):
    list_display = ('nome', 'ativa')
    search_fields = ('nome',)


@admin.register(IntegranteEquipe)
class IntegranteEquipeAdmin(ConsultaEquipeAdmin):
    list_display = ('equipe', 'usuario', 'coordenador')
    list_select_related = ('equipe', 'usuario')


@admin.register(RegraEncaminhamento)
class RegraEncaminhamentoAdmin(ConsultaEquipeAdmin):
    list_display = ('categoria', 'equipe', 'ativa')
    list_select_related = ('equipe',)


@admin.register(RegraConquista)
class RegraConquistaAdmin(ConsultaEquipeAdmin):
    list_display = ('nome', 'alvo', 'metrica', 'meta', 'ativa')


@admin.register(Conquista)
class ConquistaAdmin(ConsultaEquipeAdmin):
    list_display = ('nome', 'usuario', 'equipe', 'alcancada_em', 'meta')
    list_select_related = ('usuario', 'equipe')


@admin.register(ResolucaoConquista)
class ResolucaoConquistaAdmin(ConsultaEquipeAdmin):
    list_display = ('chamado', 'usuario', 'equipe', 'concluido_em', 'no_prazo')
    list_select_related = ('chamado', 'usuario', 'equipe')


@admin.register(PlanoConquista)
class PlanoConquistaAdmin(ConsultaEquipeAdmin):
    list_display = ('nome', 'estado', 'alvo', 'metrica', 'ativa')


@admin.register(Notificacao)
class NotificacaoAdmin(ConsultaEquipeAdmin):
    list_display = ['destinatario', 'chamado', 'tipo', 'criada_em', 'lida_em']
    list_filter = ['tipo']


@admin.register(HistoricoStatus)
class HistoricoStatusAdmin(ConsultaEquipeAdmin):
    list_display = ('chamado', 'autor', 'status_anterior', 'status_novo', 'criado_em')
    list_select_related = ('chamado', 'autor')


@admin.register(CategoriaFechamento)
class CategoriaFechamentoAdmin(ConsultaEquipeAdmin):
    list_display = ('nome', 'ativa')


@admin.register(CicloAtendimento)
class CicloAtendimentoAdmin(ConsultaEquipeAdmin):
    list_display = ('chamado', 'numero', 'equipe', 'fechado_por', 'data_fechamento')
    list_select_related = ('chamado', 'equipe', 'fechado_por')


@admin.register(Ativo)
class AtivoAdmin(ConsultaEquipeAdmin):
    list_display = ('patrimonio', 'nome', 'equipe', 'status')
    list_select_related = ('equipe',)


@admin.register(LocalAtivo)
class LocalAtivoAdmin(ConsultaEquipeAdmin):
    list_display = ('nome', 'ativo')


@admin.register(HistoricoAtivo)
class HistoricoAtivoAdmin(ConsultaEquipeAdmin):
    list_display = ('ativo', 'versao', 'autor', 'criado_em')
    list_select_related = ('ativo', 'autor')


@admin.register(HistoricoAtivoChamado)
class HistoricoAtivoChamadoAdmin(ConsultaEquipeAdmin):
    list_display = ('chamado', 'versao', 'autor', 'criado_em')
    list_select_related = ('chamado', 'autor')


@admin.register(Problema)
class ProblemaAdmin(ConsultaEquipeAdmin):
    list_display = ('id', 'titulo', 'estado', 'equipe', 'responsavel', 'ciclo_atual')
    list_select_related = ('equipe', 'responsavel')
    search_fields = ('titulo',)
    list_filter = ('estado', 'equipe')


for modelo in (NotaProblema, EventoProblema, CicloProblema, VinculoProblemaChamado, VinculoProblemaAtivo):
    admin.site.register(modelo, ConsultaEquipeAdmin)


from .models import (Mudanca, RevisaoMudanca, DecisaoMudanca, ExecucaoMudanca,
    ParticipanteExecucaoMudanca, NotaMudanca, EventoMudanca, VinculoMudancaProblema, VinculoMudancaAtivo)


@admin.register(Mudanca)
class MudancaAdmin(ConsultaEquipeAdmin):
    list_display = ('id', 'titulo', 'estado', 'equipe', 'responsavel', 'revisao_numero')
    list_select_related = ('equipe', 'responsavel')
    search_fields = ('titulo',)
    list_filter = ('estado', 'equipe', 'risco')


for modelo in (RevisaoMudanca, DecisaoMudanca, ExecucaoMudanca, ParticipanteExecucaoMudanca,
        NotaMudanca, EventoMudanca, VinculoMudancaProblema, VinculoMudancaAtivo):
    admin.site.register(modelo, ConsultaEquipeAdmin)
