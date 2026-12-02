"""Catálogo administrativo e consulta para o técnico responsável por um chamado."""
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods
from .audit import registrar
from .models import CategoriaFechamento


class CategoriaFechamentoForm(forms.ModelForm):
    versao_atual = forms.IntegerField(min_value=0, widget=forms.HiddenInput)

    class Meta:
        model = CategoriaFechamento
        fields = ['nome', 'ativa']
        labels = {'nome': 'Nome', 'ativa': 'Disponível para novos fechamentos'}
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'ativa': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['versao_atual'].initial = self.instance.versao if self.instance.pk else 0

    def clean_nome(self):
        nome = self.cleaned_data['nome'].strip()
        if CategoriaFechamento.objects.filter(chave_nome=CategoriaFechamento.normalizar_nome(nome)).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Já existe uma categoria com esse nome. Escolha outro.')
        return nome


def exigir_admin(usuario):
    if not usuario.is_active or not usuario.is_superuser:
        raise PermissionDenied


@login_required
@require_GET
@never_cache
def gerenciar(request):
    exigir_admin(request.user)
    categorias = CategoriaFechamento.objects.all()
    busca = request.GET.get('q', '').strip()[:100]
    estado = request.GET.get('estado', '')
    if estado not in ('', 'ativas', 'inativas'):
        estado = ''
    if busca:
        categorias = categorias.filter(nome__icontains=busca)
    if estado:
        categorias = categorias.filter(ativa=estado == 'ativas')
    return render(request, 'helpdesk/categorias_fechamento/lista.html', {
        'page_obj': Paginator(categorias, 20).get_page(request.GET.get('page')),
        'busca': busca, 'estado': estado,
    })


@login_required
@require_http_methods(['GET', 'POST'])
@transaction.atomic
@never_cache
def editar(request, categoria_id=None):
    exigir_admin(request.user)
    categoria = get_object_or_404(CategoriaFechamento.objects.select_for_update(), pk=categoria_id) if categoria_id else CategoriaFechamento()
    antes = {campo: getattr(categoria, campo) for campo in ('nome', 'ativa')}
    criada = categoria.pk is None
    form = CategoriaFechamentoForm(request.POST if request.method == 'POST' else None, instance=categoria)
    status = 200
    if request.method == 'POST' and form.is_valid():
        if form.cleaned_data['versao_atual'] != categoria.versao:
            form.add_error(None, 'Esta categoria foi alterada em outra página. Reabra a edição antes de salvar.')
            status = 409
        else:
            novos = {campo: form.cleaned_data[campo] for campo in ('nome', 'ativa')}
            alterados = {campo: valor for campo, valor in novos.items() if criada or antes[campo] != valor}
            try:
                with transaction.atomic():
                    if criada:
                        categoria.save()
                    elif alterados:
                        atualizados = CategoriaFechamento.objects.filter(pk=categoria.pk, versao=form.cleaned_data['versao_atual']).update(
                            **novos, chave_nome=CategoriaFechamento.normalizar_nome(novos['nome']), versao=F('versao')+1)
                        if not atualizados:
                            form.add_error(None, 'Esta categoria foi alterada em outra página. Reabra a edição antes de salvar.')
                            status = 409
                    if status != 409 and alterados:
                        mudancas = {campo: {'alterado': True} for campo in alterados if campo != 'ativa'}
                        if 'ativa' in alterados:
                            mudancas['ativa'] = {'antes': None if criada else antes['ativa'], 'depois': novos['ativa']}
                        registrar('helpdesk.categoriafechamento', categoria.pk, 'criado' if criada else 'alterado', mudancas)
                if status != 409:
                    messages.success(request, 'Categoria de fechamento criada.' if criada else 'Categoria de fechamento atualizada.')
                    return redirect('gerenciar_categorias_fechamento')
            except IntegrityError:
                form.add_error('nome', 'Já existe uma categoria com esse nome. Escolha outro.')
    return render(request, 'helpdesk/categorias_fechamento/formulario.html', {'form': form, 'categoria': categoria}, status=status)
