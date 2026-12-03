"""Formulários e consultas do inventário; edição administrativa e leitura por equipe."""
import csv
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import F, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods

from .acesso import chamados_acessiveis, equipes_acessiveis
from .audit import registrar
from .ativos import (CAMPOS, ROTULOS, ConflitoInventario, ativos_acessiveis, candidatos_ao_vinculo,
    pode_vincular_ativo, salvar_ativo, alterar_vinculo, exigir_admin, nome_usuario)
from .indicadores import celula_csv
from .models import Ativo, LocalAtivo, Equipe, HistoricoAtivoChamado, normalizar_inventario


class UsuarioAtivoChoice(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return nome_usuario(obj)


def estilizar(form):
    for campo in form.fields.values():
        if not campo.widget.is_hidden:
            campo.widget.attrs['class'] = ('form-check-input' if isinstance(campo.widget, forms.CheckboxInput)
                else 'form-select' if isinstance(campo.widget, forms.Select) else 'form-control')


class AtivoForm(forms.ModelForm):
    versao_atual = forms.IntegerField(min_value=0, widget=forms.HiddenInput)
    motivo = forms.CharField(label='Motivo do registro', max_length=500, required=False,
        widget=forms.Textarea(attrs={'rows': 2}), help_text='Explique a alteração para o histórico interno.')
    responsavel = UsuarioAtivoChoice(queryset=User.objects.none(), required=False,
        label='Responsável pelo uso', empty_label='Sem responsável')

    class Meta:
        model = Ativo
        fields = list(CAMPOS)
        labels = ROTULOS
        widgets = {'observacoes': forms.Textarea(attrs={'rows': 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        atual = self.instance
        self.fields['versao_atual'].initial = atual.versao if atual.pk else 0
        self.fields['motivo'].required = bool(atual.pk)
        self.fields['equipe'].queryset = Equipe.objects.filter(Q(ativa=True) | Q(pk=atual.equipe_id)).order_by('nome')
        self.fields['local'].queryset = LocalAtivo.objects.filter(Q(ativo=True) | Q(pk=atual.local_id))
        self.fields['responsavel'].queryset = User.objects.filter(Q(is_active=True) | Q(pk=atual.responsavel_id)).order_by('username')
        if not atual.pk:
            self.fields['equipe'].initial = Equipe.objects.filter(triagem_padrao=True, ativa=True).values_list('pk', flat=True).first()
        estilizar(self)

    def clean_patrimonio(self):
        valor = self.cleaned_data['patrimonio'].strip()
        if Ativo.objects.filter(patrimonio_chave=normalizar_inventario(valor)).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Já existe um ativo com este patrimônio.')
        return valor


class LocalAtivoForm(forms.ModelForm):
    versao_atual = forms.IntegerField(min_value=0, widget=forms.HiddenInput)

    class Meta:
        model = LocalAtivo
        fields = ['nome', 'descricao', 'ativo']
        labels = {'nome': 'Nome do local', 'descricao': 'Descrição / referência', 'ativo': 'Disponível para novas atribuições'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['versao_atual'].initial = self.instance.versao if self.instance.pk else 0
        estilizar(self)

    def clean_nome(self):
        nome = self.cleaned_data['nome'].strip()
        if LocalAtivo.objects.filter(chave_nome=normalizar_inventario(nome)).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Já existe um local com este nome.')
        return nome


class FiltrosInventario(forms.Form):
    q = forms.CharField(label='Buscar no inventário', max_length=100, required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Patrimônio, nome, fabricante, modelo ou série'}))
    status = forms.ChoiceField(label='Situação', required=False, choices=[('', 'Todas'), *Ativo.STATUS])
    tipo = forms.ChoiceField(label='Tipo', required=False, choices=[('', 'Todos'), *Ativo.TIPOS])
    equipe = forms.ModelChoiceField(queryset=Equipe.objects.none(), label='Equipe de TI', required=False, empty_label='Todas as equipes acessíveis')
    local = forms.ModelChoiceField(queryset=LocalAtivo.objects.none(), label='Local', required=False, empty_label='Todos os locais acessíveis')
    responsavel = UsuarioAtivoChoice(queryset=User.objects.none(), label='Responsável pelo uso', required=False, empty_label='Todos os responsáveis acessíveis')

    def __init__(self, usuario, *args, **kwargs):
        super().__init__(*args, **kwargs)
        base = ativos_acessiveis(usuario)
        self.fields['equipe'].queryset = equipes_acessiveis(usuario).order_by('nome')
        self.fields['local'].queryset = LocalAtivo.objects.filter(pk__in=base.values('local_id'))
        self.fields['responsavel'].queryset = User.objects.filter(pk__in=base.values('responsavel_id')).order_by('username')
        estilizar(self)


def selecionar_ativos(usuario, parametros):
    form = FiltrosInventario(usuario, parametros)
    ativos = ativos_acessiveis(usuario).select_related('equipe', 'local', 'responsavel')
    if not form.is_valid():
        return form, ativos.none()
    dados = form.cleaned_data
    if dados['q']:
        ativos = ativos.filter(busca_chave__contains=normalizar_inventario(dados['q']))
    for campo in ('status', 'tipo', 'equipe', 'local', 'responsavel'):
        if dados[campo]:
            ativos = ativos.filter(**{campo: dados[campo]})
    return form, ativos


def exigir_ti(usuario):
    if not usuario.is_active or not (usuario.is_staff or usuario.is_superuser):
        raise PermissionDenied


@login_required
@require_GET
@never_cache
def listar(request):
    exigir_ti(request.user)
    form, ativos = selecionar_ativos(request.user, request.GET)
    parametros = request.GET.copy()
    parametros.pop('page', None)
    return render(request, 'helpdesk/inventario/lista.html', {'form': form,
        'page_obj': Paginator(ativos, 25).get_page(request.GET.get('page')),
        'filtros': parametros.urlencode(), 'total': ativos.count()}, status=200 if form.is_valid() else 400)


@login_required
@require_GET
@never_cache
def detalhe(request, ativo_id):
    ativo = get_object_or_404(ativos_acessiveis(request.user).select_related('local', 'equipe', 'responsavel'), pk=ativo_id)
    eventos = ativo.historico.select_related('autor')
    pagina = Paginator(eventos, 15).get_page(request.GET.get('historico_page'))
    for evento in pagina:
        evento.linhas = [{'campo': ROTULOS.get(campo, campo), 'antes': exibir_valor(valor.get('antes')), 'depois': exibir_valor(valor.get('depois'))}
                         for campo, valor in evento.alteracoes.items()]
    referencias = HistoricoAtivoChamado.objects.filter(Q(ativo_anterior=ativo) | Q(ativo_novo=ativo)).values('chamado_id')
    chamados = chamados_acessiveis(request.user).filter(Q(ativo=ativo) | Q(pk__in=referencias)).order_by('-pk')
    from .problemas import problemas_acessiveis
    problemas = problemas_acessiveis(request.user).filter(vinculos_ativos__ativo=ativo).distinct().order_by('-pk')
    from .mudancas import mudancas_acessiveis
    return render(request, 'helpdesk/inventario/detalhe.html', {'ativo': ativo, 'historico': pagina,
        'problemas_relacionados': problemas,
        'mudancas_relacionadas': mudancas_acessiveis(request.user).filter(vinculos_ativos__ativo=ativo).distinct().order_by('-pk')[:20],
        'chamados_ativo': Paginator(chamados, 15).get_page(request.GET.get('chamados_page'))})


def exibir_valor(valor):
    return valor.get('nome', '') if isinstance(valor, dict) else valor


def erros_form(form, erro):
    for campo, mensagens in getattr(erro, 'message_dict', {'__all__': erro.messages}).items():
        form.add_error(campo if campo in form.fields else None, mensagens)


@login_required
@require_http_methods(['GET', 'POST'])
@never_cache
def editar(request, ativo_id=None):
    exigir_admin(request.user)
    ativo = get_object_or_404(Ativo, pk=ativo_id) if ativo_id else Ativo()
    form = AtivoForm(request.POST if request.method == 'POST' else None, instance=ativo)
    status = 200
    if request.method == 'POST':
        status = 400
        if form.is_valid():
            try:
                salvo, mudou = salvar_ativo(request.user, form.cleaned_data, ativo.pk)
            except ConflitoInventario:
                form.add_error(None, 'Este ativo foi alterado. Reabra a edição antes de salvar.')
                status = 409
            except ValidationError as erro:
                erros_form(form, erro)
            except IntegrityError:
                form.add_error('patrimonio', 'Já existe um ativo com este patrimônio.')
            else:
                messages.success(request, 'Ativo registrado com histórico.' if mudou else 'Nenhuma alteração necessária.')
                return redirect('detalhe_ativo', ativo_id=salvo.pk)
    return render(request, 'helpdesk/inventario/formulario.html', {'form': form, 'ativo': ativo}, status=status)


@login_required
@require_GET
@never_cache
def locais(request):
    exigir_admin(request.user)
    return render(request, 'helpdesk/inventario/locais.html',
        {'page_obj': Paginator(LocalAtivo.objects.all(), 25).get_page(request.GET.get('page'))})


@login_required
@require_http_methods(['GET', 'POST'])
@transaction.atomic
@never_cache
def editar_local(request, local_id=None):
    exigir_admin(request.user)
    local = get_object_or_404(LocalAtivo.objects.select_for_update(), pk=local_id) if local_id else LocalAtivo()
    antes = {campo: getattr(local, campo) for campo in ('nome', 'descricao', 'ativo')}
    form = LocalAtivoForm(request.POST if request.method == 'POST' else None, instance=local)
    status = 200
    if request.method == 'POST':
        status = 400
        if form.is_valid():
            if form.cleaned_data['versao_atual'] != (local.versao if local.pk else 0):
                form.add_error(None, 'Este local foi alterado. Reabra a edição antes de salvar.')
                status = 409
            else:
                valores = {campo: form.cleaned_data[campo] for campo in antes}
                mudou = not local.pk or any(antes[campo] != valor for campo, valor in valores.items())
                criado = not local.pk
                try:
                    with transaction.atomic():
                        if criado:
                            local.save()
                        elif mudou:
                            if not LocalAtivo.objects.filter(pk=local.pk, versao=form.cleaned_data['versao_atual']).update(
                                    **valores, chave_nome=normalizar_inventario(valores['nome']), versao=F('versao')+1):
                                raise ConflitoInventario
                        if mudou:
                            registrar('helpdesk.localativo', local.pk, 'criado' if criado else 'alterado',
                                {campo: {'alterado': True} for campo in valores if criado or antes[campo] != valores[campo]})
                except ConflitoInventario:
                    form.add_error(None, 'Este local foi alterado. Reabra a edição antes de salvar.')
                    status = 409
                except IntegrityError:
                    form.add_error('nome', 'Já existe um local com este nome.')
                else:
                    messages.success(request, 'Local registrado. Os vínculos históricos foram preservados.')
                    return redirect('gerenciar_locais_ativos')
    return render(request, 'helpdesk/inventario/local_formulario.html', {'form': form, 'local': local}, status=status)


class VinculoAtivoForm(forms.Form):
    ativo = forms.ModelChoiceField(queryset=Ativo.objects.none(), required=False, label='Ativo do chamado', empty_label='Sem ativo / remover vínculo')
    motivo = forms.CharField(max_length=500, label='Motivo do vínculo ou alteração', widget=forms.Textarea(attrs={'rows': 2}))
    versao_status = forms.IntegerField(min_value=0, widget=forms.HiddenInput)
    versao_atribuicao = forms.IntegerField(min_value=0, widget=forms.HiddenInput)
    versao_ativo = forms.IntegerField(min_value=0, widget=forms.HiddenInput)

    def __init__(self, chamado, *args, **kwargs):
        kwargs.setdefault('auto_id', 'id_vinculo_%s')
        super().__init__(*args, **kwargs)
        self.fields['ativo'].queryset = candidatos_ao_vinculo(chamado)
        for campo in ('versao_status', 'versao_atribuicao', 'versao_ativo'):
            self.fields[campo].initial = getattr(chamado, campo)
        if chamado.ativo_id and self.fields['ativo'].queryset.filter(pk=chamado.ativo_id).exists():
            self.fields['ativo'].initial = chamado.ativo_id
        estilizar(self)


@login_required
@require_http_methods(['POST'])
@never_cache
def vincular(request, chamado_id):
    from .views import _chamado_visivel, _contexto_detalhes
    chamado = _chamado_visivel(request.user, chamado_id)
    if not pode_vincular_ativo(request.user, chamado):
        raise PermissionDenied
    form = VinculoAtivoForm(chamado, request.POST)
    status = 400
    if form.is_valid():
        try:
            mudou = alterar_vinculo(chamado, request.user, form.cleaned_data)
        except ConflitoInventario:
            form.add_error(None, 'O chamado ou o vínculo foi alterado. Reabra a página antes de salvar.')
            status = 409
        except ValidationError as erro:
            erros_form(form, erro)
        else:
            messages.success(request, 'Vínculo do ativo atualizado.' if mudou else 'O vínculo já está atualizado.')
            return redirect('detalhes_chamado', id=chamado.pk)
    contexto = _contexto_detalhes(request.user, chamado)
    contexto.update(ativo_form=form, ativo_expandido=True)
    return render(request, 'helpdesk/detalhes_chamado.html', contexto, status=status)


@login_required
@require_GET
@never_cache
def exportar(request):
    exigir_admin(request.user)
    form, ativos = selecionar_ativos(request.user, request.GET)
    if not form.is_valid():
        return render(request, 'helpdesk/inventario/lista.html',
            {'form': form, 'page_obj': Paginator(ativos, 25).get_page(1), 'total': 0}, status=400)
    resposta = HttpResponse(content_type='text/csv; charset=utf-8', headers={
        'Content-Disposition': f'attachment; filename="nexaltri-inventario-{timezone.localdate():%Y-%m-%d}.csv"',
        'X-Content-Type-Options': 'nosniff'})
    resposta.write('\ufeff')
    writer = csv.writer(resposta, delimiter=';', quoting=csv.QUOTE_ALL)
    writer.writerow(['Patrimônio', 'Nome', 'Tipo', 'Fabricante', 'Modelo', 'Número de série',
        'Situação', 'Local', 'Equipe de TI', 'Responsável pelo uso', 'Observações internas'])
    for ativo in ativos.iterator(chunk_size=1000):
        writer.writerow([celula_csv(v) for v in (ativo.patrimonio, ativo.nome, ativo.get_tipo_display(),
            ativo.fabricante, ativo.modelo, ativo.numero_serie, ativo.get_status_display(), ativo.local.nome,
            ativo.equipe.nome, nome_usuario(ativo.responsavel) if ativo.responsavel else '', ativo.observacoes)])
    return resposta
