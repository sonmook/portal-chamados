"""Planejamento, autorização por revisão e resultado independente do atendimento."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from .estados_mudancas import ESTADOS, PLANEJAMENTO, APROVADA, RISCOS, FINAIS


class Mudanca(models.Model):
    titulo = models.CharField(max_length=200, verbose_name='Título')
    objetivo = models.TextField(max_length=10000, blank=True, verbose_name='Justificativa e objetivo')
    escopo = models.TextField(max_length=4000, blank=True, verbose_name='Escopo / serviço afetado')
    impacto = models.TextField(max_length=2000, blank=True, verbose_name='Impacto previsto')
    risco = models.CharField(max_length=12, choices=RISCOS, blank=True)
    justificativa_risco = models.TextField(max_length=2000, blank=True, verbose_name='Justificativa do risco')
    janela_inicio = models.DateTimeField(null=True, blank=True, verbose_name='Início da janela')
    janela_fim = models.DateTimeField(null=True, blank=True, verbose_name='Fim da janela')
    plano_execucao = models.TextField(max_length=10000, blank=True, verbose_name='Plano de execução')
    plano_validacao = models.TextField(max_length=4000, blank=True, verbose_name='Plano de validação')
    plano_reversao = models.TextField(max_length=10000, blank=True, verbose_name='Plano de reversão / contingência')
    irreversibilidade = models.TextField(max_length=4000, blank=True, verbose_name='Justificativa de irreversibilidade')
    equipe = models.ForeignKey('helpdesk.Equipe', on_delete=models.PROTECT, related_name='mudancas')
    responsavel = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True,
        blank=True, related_name='mudancas_atribuidas', verbose_name='Responsável executor')
    criado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='mudancas_criadas')
    criado_em = models.DateTimeField(default=timezone.now, editable=False)
    atualizado_em = models.DateTimeField(default=timezone.now, editable=False)
    estado = models.CharField(max_length=16, choices=ESTADOS, default=PLANEJAMENTO, editable=False)
    versao = models.PositiveIntegerField(default=1, editable=False)
    revisao_numero = models.PositiveIntegerField(default=0, editable=False)
    revisao_atual = models.ForeignKey('helpdesk.RevisaoMudanca', null=True, blank=True,
        on_delete=models.PROTECT, related_name='+', editable=False)
    autores_plano = models.JSONField(default=list, editable=False)

    class Meta:
        ordering = ['-atualizado_em', '-pk']
        verbose_name = 'Mudança'
        verbose_name_plural = 'Mudanças'
        indexes = [models.Index(fields=['equipe', 'estado'], name='mud_equipe_estado_idx'),
            models.Index(fields=['responsavel', 'estado'], name='mud_resp_estado_idx')]
        constraints = [
            models.CheckConstraint(condition=models.Q(estado__in=[e for e, _ in ESTADOS]), name='mud_estado_valido'),
            models.CheckConstraint(condition=models.Q(risco__in=['']+[e for e, _ in RISCOS]), name='mud_risco_valido'),
            models.CheckConstraint(condition=models.Q(versao__gte=1), name='mud_versao_positiva'),
            models.CheckConstraint(condition=(models.Q(janela_inicio__isnull=True, janela_fim__isnull=True) |
                models.Q(janela_inicio__isnull=False, janela_fim__isnull=False,
                    janela_fim__gt=models.F('janela_inicio'))), name='mud_janela_valida'),
            models.CheckConstraint(condition=~models.Q(estado=APROVADA) | models.Q(revisao_atual__isnull=False), name='mud_aprovacao_com_revisao'),
        ]

    def clean(self):
        super().clean()
        erros = {}
        for campo in ('titulo', 'objetivo', 'escopo', 'impacto', 'justificativa_risco',
                'plano_execucao', 'plano_validacao', 'plano_reversao', 'irreversibilidade'):
            setattr(self, campo, getattr(self, campo).strip())
            if len(getattr(self, campo)) > self._meta.get_field(campo).max_length:
                erros[campo] = 'O texto ultrapassa o limite deste campo.'
        if erros:
            raise ValidationError(erros)
        if not self.titulo:
            raise ValidationError({'titulo': 'Preencha o título.'})
        if any(v is not None and timezone.is_naive(v) for v in (self.janela_inicio, self.janela_fim)):
            raise ValidationError({'janela_inicio': 'Informe datas com fuso horário.'})
        if bool(self.janela_inicio) != bool(self.janela_fim) or (
                self.janela_inicio and self.janela_inicio >= self.janela_fim):
            raise ValidationError({'janela_fim': 'Informe início e fim, com o fim depois do início.'})

    @property
    def janela_expirada(self):
        return bool(self.janela_fim and timezone.now() >= self.janela_fim)

    def __str__(self):
        return f'MUD #{self.pk} — {self.titulo}'


class RevisaoMudanca(models.Model):
    SITUACOES = [('pendente', 'Em aprovação'), ('aprovada', 'Aprovada'), ('reprovada', 'Reprovada'),
        ('retirada', 'Retirada'), ('invalidada', 'Invalidada')]
    mudanca = models.ForeignKey(Mudanca, on_delete=models.PROTECT, related_name='revisoes')
    numero = models.PositiveIntegerField()
    plano = models.JSONField()
    autores = models.JSONField(default=list)
    referencias = models.JSONField(default=dict)
    submetido_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    submetido_em = models.DateTimeField(default=timezone.now, editable=False)
    situacao = models.CharField(max_length=12, choices=SITUACOES, default='pendente')

    class Meta:
        ordering = ['-numero', '-pk']
        constraints = [models.UniqueConstraint(fields=['mudanca', 'numero'], name='mud_revisao_numero_unico'),
            models.CheckConstraint(condition=models.Q(numero__gte=1), name='mud_revisao_positiva'),
            models.CheckConstraint(condition=models.Q(situacao__in=['pendente', 'aprovada', 'reprovada', 'retirada', 'invalidada']), name='mud_revisao_situacao_valida')]


class DecisaoMudanca(models.Model):
    revisao = models.OneToOneField(RevisaoMudanca, on_delete=models.PROTECT, related_name='decisao')
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    resultado = models.CharField(max_length=12, choices=[('aprovada', 'Aprovada'), ('reprovada', 'Reprovada')])
    parecer = models.TextField(max_length=2000)
    ciencia_irreversibilidade = models.BooleanField(default=False)
    criado_em = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(resultado__in=['aprovada', 'reprovada']), name='mud_decisao_valida')]


class ExecucaoMudanca(models.Model):
    mudanca = models.OneToOneField(Mudanca, on_delete=models.PROTECT, related_name='execucao')
    revisao = models.ForeignKey(RevisaoMudanca, on_delete=models.PROTECT, related_name='execucoes')
    iniciado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    iniciado_em = models.DateTimeField(default=timezone.now, editable=False)
    fim_execucao = models.DateTimeField(null=True, blank=True, editable=False)
    reversao_iniciada_em = models.DateTimeField(null=True, blank=True, editable=False)
    concluido_em = models.DateTimeField(null=True, blank=True, editable=False)
    relato_execucao = models.TextField(max_length=10000, blank=True, verbose_name='Execução realizada')
    validacao = models.TextField(max_length=10000, blank=True, verbose_name='Validação realizada')
    relato_reversao = models.TextField(max_length=10000, blank=True, verbose_name='Reversão realizada')
    impacto_residual = models.TextField(max_length=4000, blank=True, verbose_name='Impacto residual')
    encaminhamento = models.TextField(max_length=4000, blank=True)
    resultado = models.CharField(max_length=16, blank=True, choices=[('', 'Em curso'),
        *[(e, n) for e, n in ESTADOS if e in FINAIS and e != 'cancelada']])
    finalizado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name='+')

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(resultado__in=['', 'concluida', 'revertida', 'falhou']), name='mud_exec_resultado_valido'),
            models.CheckConstraint(condition=models.Q(resultado='') | models.Q(concluido_em__isnull=False, finalizado_por__isnull=False), name='mud_exec_fim_identificado')]


class ParticipanteExecucaoMudanca(models.Model):
    execucao = models.ForeignKey(ExecucaoMudanca, on_delete=models.PROTECT, related_name='participantes')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    registrado_em = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['execucao', 'usuario'], name='mud_exec_participante_unico')]


class NotaMudanca(models.Model):
    mudanca = models.ForeignKey(Mudanca, on_delete=models.PROTECT, related_name='notas')
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    texto = models.TextField(max_length=10000)
    versao = models.PositiveIntegerField()
    criado_em = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ['-criado_em', '-pk']
        constraints = [models.UniqueConstraint(fields=['mudanca', 'versao'], name='mud_nota_versao_unica')]


class EventoMudanca(models.Model):
    mudanca = models.ForeignKey(Mudanca, on_delete=models.PROTECT, related_name='eventos')
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    acao = models.CharField(max_length=24)
    versao = models.PositiveIntegerField()
    motivo = models.TextField(max_length=2000, blank=True)
    alteracoes = models.JSONField(default=dict)
    problema = models.ForeignKey('helpdesk.Problema', on_delete=models.PROTECT, null=True, blank=True, related_name='+')
    ativo = models.ForeignKey('helpdesk.Ativo', on_delete=models.PROTECT, null=True, blank=True, related_name='+')
    ativo_patrimonio = models.CharField(max_length=80, blank=True)
    ativo_nome = models.CharField(max_length=150, blank=True)
    criado_em = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ['-versao', '-pk']
        constraints = [models.UniqueConstraint(fields=['mudanca', 'versao'], name='mud_evento_versao_unica')]


class VinculoMudancaProblema(models.Model):
    mudanca = models.ForeignKey(Mudanca, on_delete=models.PROTECT, related_name='vinculos_problemas')
    problema = models.ForeignKey('helpdesk.Problema', on_delete=models.PROTECT, related_name='vinculos_mudancas')
    vigente = models.BooleanField(default=True)

    class Meta:
        ordering = ['pk']
        constraints = [models.UniqueConstraint(fields=['mudanca', 'problema'], name='mud_prb_par_unico')]


class VinculoMudancaAtivo(models.Model):
    mudanca = models.ForeignKey(Mudanca, on_delete=models.PROTECT, related_name='vinculos_ativos')
    ativo = models.ForeignKey('helpdesk.Ativo', on_delete=models.PROTECT, related_name='vinculos_mudancas')
    vigente = models.BooleanField(default=True)
    patrimonio = models.CharField(max_length=80)
    nome = models.CharField(max_length=150)

    class Meta:
        ordering = ['pk']
        constraints = [models.UniqueConstraint(fields=['mudanca', 'ativo'], name='mud_ativo_par_unico')]
