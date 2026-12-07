from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.forms.utils import ErrorDict

from .acesso import equipes_acessiveis
from .ativos import ativos_acessiveis
from .estados_mudancas import ESTADOS, RISCOS, EM_EXECUCAO, PLANEJAMENTO
from .forms_problemas import _id
from .inventario import estilizar, UsuarioAtivoChoice
from .models import Mudanca, Equipe
from .mudancas import PLANO, RELATOS, permissoes, mudancas_acessiveis, avaliar_prontidao
from .problemas import problemas_acessiveis


def executores(equipe_id):
    return User.objects.filter(is_active=True, is_staff=True).filter(
        Q(is_superuser=True) | Q(vinculos_equipes__equipe_id=equipe_id,
            vinculos_equipes__equipe__ativa=True)).distinct().order_by('username')


def validar_carregamento(form):
    """Valida só seletores/versão, sem ModelForm.clean nem validação dos textos."""
    form._errors = ErrorDict()
    form.cleaned_data = {}
    for nome in ('equipe', 'versao_atual'):
        try:
            form.cleaned_data[nome] = form.fields[nome].clean(form.data.get(nome))
        except ValidationError as erro:
            form.add_error(nome, erro)
    aviso = ''
    if 'equipe' in form.cleaned_data:
        selecionado = form.data.get('responsavel')
        if selecionado and not form.fields['responsavel'].queryset.filter(pk=_id(selecionado)).exists():
            form.data = form.data.copy()
            form.data['responsavel'] = ''
            aviso = 'O executor anterior não é elegível na equipe selecionada. Escolha outro executor.'
            if not form.fields['responsavel'].required:
                aviso += ' No planejamento, você também pode deixar o executor a definir.'
    return aviso


def recusar_intencao(form):
    form._errors = ErrorDict()
    form.cleaned_data = {}
    form.add_error(None, 'Escolha Carregar executores ou Salvar para continuar.')


class PlanoMudancaForm(forms.ModelForm):
    versao_atual = forms.IntegerField(min_value=0, widget=forms.HiddenInput)
    responsavel = UsuarioAtivoChoice(queryset=User.objects.none(), required=False,
        label='Responsável executor', empty_label='Definir durante o planejamento')

    class Meta:
        model = Mudanca
        fields = [*PLANO, 'equipe', 'responsavel']
        widgets = {c: forms.Textarea(attrs={'rows': 3}) for c in PLANO
            if c not in ('titulo', 'risco', 'janela_inicio', 'janela_fim')}
        widgets.update({c: forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'})
            for c in ('janela_inicio', 'janela_fim')})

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
            self.initial['equipe'] = equipe_id
            self.fields['responsavel'].queryset = executores(equipe_id) if equipes.filter(pk=equipe_id).exists() else User.objects.none()
            self.order_fields(['equipe', 'responsavel', *PLANO, 'versao_atual'])
        self.fields['risco'].empty_label = 'Definir durante o planejamento'
        for c in ('janela_inicio', 'janela_fim'):
            self.fields[c].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S']
            self.fields[c].help_text = 'Horário local de São Paulo. A janela precisa ser futura ao submeter e aprovar.'
            if self.is_bound and self.data.get(c):
                try:
                    self.fields[c].to_python(self.data[c])
                except ValidationError:
                    # datetime-local apagaria visualmente uma data inválida ao reapresentar o HTML.
                    self.fields[c].widget = forms.TextInput(attrs={'placeholder': 'AAAA-MM-DDTHH:MM'})
        self.fields['irreversibilidade'].help_text = 'Se não houver reversão técnica, justifique e descreva a contingência no plano de reversão. O aprovador precisará confirmar ciência.'
        estilizar(self)


class VersaoMudancaForm(forms.Form):
    versao_atual = forms.IntegerField(min_value=1, widget=forms.HiddenInput)

    def __init__(self, m, *args, nome='acao', **kwargs):
        kwargs.setdefault('auto_id', f'id_mud_{nome}_%s')
        super().__init__(*args, **kwargs)
        self.fields['versao_atual'].initial = m.versao
        estilizar(self)


class MotivoMudancaForm(VersaoMudancaForm):
    motivo = forms.CharField(max_length=2000, label='Motivo / parecer', widget=forms.Textarea(attrs={'rows': 3}))


NOMES_ACOES = [('assumir', 'Assumir planejamento'), ('submeter', 'Submeter à aprovação'),
    ('aprovar', 'Aprovar revisão'), ('reprovar', 'Reprovar revisão'), ('replanejar', 'Retornar ao planejamento'),
    ('iniciar', 'Iniciar execução'), ('relato', 'Salvar relato sem alterar situação'),
    ('validar', 'Enviar para validação'), ('concluir', 'Aceitar e concluir'),
    ('reverter', 'Iniciar reversão / contingência'), ('revertida', 'Aceitar restauração e encerrar'),
    ('falhou', 'Encerrar como falha'), ('cancelar', 'Cancelar antes da execução')]


def acoes_disponiveis(usuario, m):
    p = permissoes(usuario, m)
    return [(c, n) for c, n in NOMES_ACOES if p['decidir' if c in ('aprovar', 'reprovar') else c]]


class AcoesMudancaSelect(forms.Select):
    bloquear_submissao = False

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        opcao = super().create_option(name, value, label, selected, index, subindex, attrs)
        if value == 'submeter' and self.bloquear_submissao:
            opcao['attrs']['disabled'] = True
        return opcao


class AcaoMudancaForm(MotivoMudancaForm):
    acao = forms.ChoiceField(label='Próxima ação', widget=AcoesMudancaSelect)
    ciencia_irreversibilidade = forms.BooleanField(required=False, label='Li a irreversibilidade e a contingência desta revisão')
    resultado_confirmado = forms.BooleanField(required=False, label='Confirmei os critérios de sucesso ou a restauração efetiva')

    def __init__(self, usuario, m, *args, prontidao=None, **kwargs):
        super().__init__(m, *args, nome='transicao', **kwargs)
        self.fields['acao'].choices = [('', 'Selecione uma ação'), *acoes_disponiveis(usuario, m)]
        if m.estado == PLANEJAMENTO:
            prontidao = prontidao if prontidao is not None else avaliar_prontidao(m)
            self.fields['acao'].widget.bloquear_submissao = not prontidao['pronto']
            self.fields['acao'].widget.attrs['aria-describedby'] = 'orientacao-submissao-mud'
        if not m.irreversibilidade or not permissoes(usuario, m)['decidir']:
            self.fields.pop('ciencia_irreversibilidade')
        if m.estado not in EM_EXECUCAO:
            self.fields.pop('resultado_confirmado')
        else:
            from .models import ExecucaoMudanca
            e = ExecucaoMudanca.objects.filter(mudanca=m).first()
            for c in RELATOS:
                campo = ExecucaoMudanca._meta.get_field(c)
                self.fields[c] = forms.CharField(max_length=campo.max_length, required=False,
                    label=campo.verbose_name.capitalize(), widget=forms.Textarea(attrs={'rows': 3}),
                    initial=getattr(e, c, ''))
        estilizar(self)


class NotaMudancaForm(VersaoMudancaForm):
    texto = forms.CharField(max_length=10000, label='Nota interna', widget=forms.Textarea(attrs={'rows': 3}))


class DistribuicaoMudancaForm(MotivoMudancaForm):
    equipe = forms.ModelChoiceField(queryset=Equipe.objects.none(), label='Equipe de destino')
    responsavel = UsuarioAtivoChoice(queryset=User.objects.none(), required=False, label='Responsável executor', empty_label='Sem executor')

    def __init__(self, m, *args, equipe_inicial=None, **kwargs):
        super().__init__(m, *args, nome='distribuir', **kwargs)
        self.fields['equipe'].queryset = Equipe.objects.filter(ativa=True)
        if m.estado in EM_EXECUCAO:
            self.fields['equipe'].queryset = self.fields['equipe'].queryset.filter(pk=m.equipe_id)
            self.fields['responsavel'].required = True
        pk = _id(self.data.get('equipe')) if self.is_bound else (_id(equipe_inicial) or m.equipe_id)
        self.initial['equipe'] = pk
        self.fields['responsavel'].queryset = executores(pk) if self.fields['equipe'].queryset.filter(pk=pk).exists() else User.objects.none()
        if self.fields['responsavel'].queryset.filter(pk=m.responsavel_id).exists():
            self.initial['responsavel'] = m.responsavel_id
        self.order_fields(['equipe', 'responsavel', 'motivo', 'versao_atual'])
        estilizar(self)


class VinculoMudancaForm(MotivoMudancaForm):
    def __init__(self, usuario, m, tipo, *args, **kwargs):
        super().__init__(m, *args, nome='vinculo_'+tipo, **kwargs)
        qs = problemas_acessiveis(usuario) if tipo == 'problema' else ativos_acessiveis(usuario).exclude(status='baixado')
        self.fields['alvo'] = forms.ModelChoiceField(queryset=qs.filter(equipe_id=m.equipe_id).order_by('pk'),
            label='PRB da equipe' if tipo == 'problema' else 'Ativo da equipe', empty_label='Selecione uma referência')
        estilizar(self)


class FiltrosMudancas(forms.Form):
    q = forms.CharField(label='Buscar mudança', max_length=200, required=False, widget=forms.TextInput(attrs={'placeholder': 'Número ou título da mudança'}))
    estado = forms.ChoiceField(label='Situação', choices=[('', 'Todas'), *ESTADOS], required=False)
    risco = forms.ChoiceField(label='Risco', choices=[('', 'Todos'), *RISCOS], required=False)
    equipe = forms.ModelChoiceField(queryset=Equipe.objects.none(), label='Equipe', required=False, empty_label='Todas as equipes acessíveis')
    responsavel = UsuarioAtivoChoice(queryset=User.objects.none(), label='Executor', required=False, empty_label='Todos os executores acessíveis')
    inicio_de = forms.DateField(label='Início planejado a partir de', required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    inicio_ate = forms.DateField(label='Início planejado até', required=False, widget=forms.DateInput(attrs={'type': 'date'}))

    def __init__(self, usuario, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['equipe'].queryset = equipes_acessiveis(usuario)
        self.fields['responsavel'].queryset = User.objects.filter(pk__in=mudancas_acessiveis(usuario).values('responsavel_id')).order_by('username')
        estilizar(self)

    def clean(self):
        dados = super().clean()
        if dados.get('inicio_de') and dados.get('inicio_ate') and dados['inicio_de'] > dados['inicio_ate']:
            self.add_error('inicio_ate', 'O fim do filtro deve ser igual ou posterior ao início.')
        return dados
