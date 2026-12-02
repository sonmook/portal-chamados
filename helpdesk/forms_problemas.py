from django import forms
from django.contrib.auth.models import User

from .acesso import equipes_acessiveis, chamados_com_acesso_interno
from .ativos import ativos_acessiveis
from .estados_problemas import ESTADOS, ABERTO, INVESTIGACAO, TRATAMENTO, RESOLVIDO, ENCERRADO, CANCELADO
from .inventario import estilizar, UsuarioAtivoChoice
from .models import Problema, Equipe
from .problemas import CADASTRO, INVESTIGACAO_CAMPOS, ROTULOS, permissoes, problemas_acessiveis


def _id(valor):
    try:
        numero = int(valor)
        return numero if 0 < numero <= 9223372036854775807 else None
    except (ValueError, TypeError):
        return None


class VersaoProblemaForm(forms.Form):
    versao_atual = forms.IntegerField(min_value=1, widget=forms.HiddenInput)

    def __init__(self, problema, *args, nome='acao', **kwargs):
        kwargs.setdefault('auto_id', f'id_prb_{nome}_%s')
        super().__init__(*args, **kwargs)
        self.fields['versao_atual'].initial = problema.versao
        estilizar(self)


class CadastroProblemaForm(forms.ModelForm):
    versao_atual = forms.IntegerField(min_value=0, widget=forms.HiddenInput)
    responsavel = UsuarioAtivoChoice(queryset=User.objects.none(), required=False,
        label='Responsável técnico', empty_label='Sem responsável / fila da equipe')

    class Meta:
        model = Problema
        fields = [*CADASTRO, 'equipe', 'responsavel']
        labels = ROTULOS
        widgets = {c: forms.Textarea(attrs={'rows': 3}) for c in ('descricao', 'sintoma', 'impacto')}

    def __init__(self, usuario, *args, equipe_inicial=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['versao_atual'].initial = self.instance.versao if self.instance.pk else 0
        if self.instance.pk:
            self.fields.pop('equipe')
            self.fields.pop('responsavel')
        else:
            equipes = equipes_acessiveis(usuario).filter(ativa=True)
            self.fields['equipe'].queryset = equipes
            equipe_id = _id(self.data.get('equipe')) if self.is_bound else _id(equipe_inicial)
            if not self.is_bound and not equipes.filter(pk=equipe_id).exists():
                equipe_id = equipes.values_list('pk', flat=True).first()
            self.fields['equipe'].initial = equipe_id
            self.initial['equipe'] = equipe_id
            self.fields['equipe'].widget = forms.HiddenInput()
            if equipes.filter(pk=equipe_id).exists():
                self.fields['responsavel'].queryset = User.objects.filter(is_active=True, is_staff=True,
                    vinculos_equipes__equipe_id=equipe_id).order_by('username')
            self.fields['responsavel'].help_text = 'Somente técnicos ativos da equipe selecionada. Use o seletor de equipe acima para carregar outros integrantes.'
        estilizar(self)


class InvestigacaoProblemaForm(forms.ModelForm):
    versao_atual = forms.IntegerField(min_value=1, widget=forms.HiddenInput)

    class Meta:
        model = Problema
        fields = list(INVESTIGACAO_CAMPOS)
        labels = ROTULOS
        widgets = {c: forms.Textarea(attrs={'rows': 4}) for c in INVESTIGACAO_CAMPOS if c != 'causa_confirmada'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['versao_atual'].initial = self.instance.versao
        self.fields['causa_confirmada'].help_text = 'Confirme somente após registrar o diagnóstico e a causa raiz. Contorno não substitui solução definitiva.'
        estilizar(self)


class NotaProblemaForm(VersaoProblemaForm):
    texto = forms.CharField(max_length=10000, label='Nota interna de investigação', widget=forms.Textarea(attrs={'rows': 3}))


class MotivoProblemaForm(VersaoProblemaForm):
    motivo = forms.CharField(max_length=500, label='Motivo', widget=forms.Textarea(attrs={'rows': 2}))


def transicoes_disponiveis(usuario, problema):
    p = permissoes(usuario, problema)
    escolhas = []
    if p['investigar'] and problema.estado in (ABERTO, TRATAMENTO):
        escolhas.append((INVESTIGACAO, 'Iniciar investigação' if problema.estado == ABERTO else 'Retomar investigação'))
    if p['investigar'] and problema.estado == INVESTIGACAO:
        escolhas.append((TRATAMENTO, 'Iniciar tratamento'))
    if p['investigar'] and problema.estado in (INVESTIGACAO, TRATAMENTO):
        escolhas.append((RESOLVIDO, 'Resolver problema'))
    if p['encerrar']:
        escolhas.append((ENCERRADO, 'Aceitar e encerrar'))
    if p['cancelar']:
        escolhas.append((CANCELADO, 'Cancelar problema'))
    if p['reabrir']:
        escolhas.append(('reabrir', 'Reabrir em novo ciclo'))
    return escolhas


class TransicaoProblemaForm(MotivoProblemaForm):
    destino = forms.ChoiceField(label='Próxima ação')

    def __init__(self, usuario, problema, *args, **kwargs):
        super().__init__(problema, *args, nome='transicao', **kwargs)
        self.fields['destino'].choices = transicoes_disponiveis(usuario, problema)
        if (self.is_bound and self.data.get('destino') == ENCERRADO) or (not self.is_bound and problema.estado == RESOLVIDO):
            self.fields['motivo'] = forms.CharField(label='Parecer / motivo', max_length=2000, widget=forms.Textarea(attrs={'rows': 3}))
        estilizar(self)


class DistribuicaoProblemaForm(MotivoProblemaForm):
    equipe = forms.ModelChoiceField(queryset=Equipe.objects.none(), label='Equipe de destino')
    responsavel = UsuarioAtivoChoice(queryset=User.objects.none(), required=False,
        label='Responsável no destino', empty_label='Sem responsável / fila da equipe')

    def __init__(self, problema, *args, equipe_inicial=None, **kwargs):
        super().__init__(problema, *args, nome='distribuir', **kwargs)
        self.fields['equipe'].queryset = Equipe.objects.filter(ativa=True)
        equipe_id = _id(self.data.get('equipe')) if self.is_bound else (_id(equipe_inicial) or problema.equipe_id)
        self.fields['equipe'].initial = equipe_id
        self.fields['equipe'].widget = forms.HiddenInput()
        if self.fields['equipe'].queryset.filter(pk=equipe_id).exists():
            self.fields['responsavel'].queryset = User.objects.filter(is_active=True, is_staff=True,
                vinculos_equipes__equipe_id=equipe_id).order_by('username')
        if self.fields['responsavel'].queryset.filter(pk=problema.responsavel_id).exists():
            self.fields['responsavel'].initial = problema.responsavel_id
        estilizar(self)


class VinculoProblemaForm(MotivoProblemaForm):
    def __init__(self, usuario, problema, tipo, *args, **kwargs):
        super().__init__(problema, *args, nome='vinculo_'+tipo, **kwargs)
        alvos = chamados_com_acesso_interno(usuario) if tipo == 'chamado' else ativos_acessiveis(usuario).exclude(status='baixado')
        self.fields['alvo'] = forms.ModelChoiceField(queryset=alvos.filter(equipe_id=problema.equipe_id).order_by('pk'),
            label='Chamado da equipe' if tipo == 'chamado' else 'Ativo da equipe', empty_label='Selecione uma referência')
        estilizar(self)


class FiltrosProblemas(forms.Form):
    q = forms.CharField(label='Buscar problema', max_length=200, required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Número ou título do PRB'}))
    estado = forms.ChoiceField(label='Situação', choices=[('', 'Todas'), *ESTADOS], required=False)
    prioridade = forms.ChoiceField(label='Prioridade', choices=[('', 'Todas'), *Problema.PRIORIDADES], required=False)
    equipe = forms.ModelChoiceField(queryset=Equipe.objects.none(), label='Equipe', required=False, empty_label='Todas as equipes acessíveis')
    responsavel = UsuarioAtivoChoice(queryset=User.objects.none(), label='Responsável', required=False, empty_label='Todos os responsáveis acessíveis')
    causa = forms.ChoiceField(label='Causa', choices=[('', 'Todas'), ('confirmada', 'Confirmada'), ('hipotese', 'Não confirmada'), ('conhecido', 'Erro conhecido com contorno')], required=False)

    def __init__(self, usuario, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['equipe'].queryset = equipes_acessiveis(usuario)
        self.fields['responsavel'].queryset = User.objects.filter(pk__in=problemas_acessiveis(usuario).values('responsavel_id')).order_by('username')
        estilizar(self)
