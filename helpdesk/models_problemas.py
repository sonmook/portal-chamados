"""Registros internos de problemas, independentes dos ciclos de atendimento."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from .estados_problemas import ESTADOS, ABERTO, RESOLVIDO, ENCERRADO, CANCELADO


class InvestigacaoProblema(models.Model):
    diagnostico = models.TextField(max_length=4000, blank=True, verbose_name='Diagnóstico')
    contorno = models.TextField(max_length=4000, blank=True)
    causa_raiz = models.TextField(max_length=4000, blank=True, verbose_name='Causa raiz')
    causa_confirmada = models.BooleanField(default=False)
    solucao = models.TextField(max_length=10000, blank=True, verbose_name='Solução definitiva')
    validacao = models.TextField(max_length=4000, blank=True, verbose_name='Validação da solução')

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        for campo in ('diagnostico', 'contorno', 'causa_raiz', 'solucao', 'validacao'):
            setattr(self, campo, getattr(self, campo).strip())
        if self.causa_confirmada and (not self.diagnostico or not self.causa_raiz):
            raise ValidationError({'causa_confirmada': 'Confirme a causa somente com diagnóstico e causa raiz preenchidos.'})

    @property
    def erro_conhecido(self):
        return self.causa_confirmada and bool(self.contorno.strip())


class Problema(InvestigacaoProblema):
    PRIORIDADES = [('Baixa', 'Baixa'), ('Normal', 'Normal'), ('Alta', 'Alta'), ('Crítica', 'Crítica')]
    titulo = models.CharField(max_length=200, verbose_name='Título')
    descricao = models.TextField(max_length=10000, verbose_name='Descrição')
    sintoma = models.TextField(max_length=1000)
    impacto = models.TextField(max_length=2000, blank=True)
    prioridade = models.CharField(max_length=20, choices=PRIORIDADES, default='Normal')
    estado = models.CharField(max_length=16, choices=ESTADOS, default=ABERTO, editable=False)
    equipe = models.ForeignKey('helpdesk.Equipe', on_delete=models.PROTECT, related_name='problemas')
    responsavel = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        null=True, blank=True, related_name='problemas_atribuidos', verbose_name='Responsável técnico')
    criado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='problemas_criados')
    criado_em = models.DateTimeField(default=timezone.now, editable=False)
    atualizado_em = models.DateTimeField(default=timezone.now, editable=False)
    ciclo_iniciado_em = models.DateTimeField(default=timezone.now, editable=False)
    concluido_em = models.DateTimeField(null=True, blank=True, editable=False)
    encerrado_em = models.DateTimeField(null=True, blank=True, editable=False)
    ciclo_atual = models.PositiveIntegerField(default=1, editable=False)
    versao = models.PositiveIntegerField(default=1, editable=False)

    class Meta:
        ordering = ['-atualizado_em', '-pk']
        verbose_name = 'Problema / PRB'
        verbose_name_plural = 'Problemas / PRBs'
        indexes = [models.Index(fields=['equipe', 'estado'], name='prb_equipe_estado_idx'),
            models.Index(fields=['responsavel', 'estado'], name='prb_resp_estado_idx')]
        constraints = [
            models.CheckConstraint(condition=models.Q(estado__in=[e[0] for e in ESTADOS]), name='prb_estado_valido'),
            models.CheckConstraint(condition=models.Q(prioridade__in=['Baixa', 'Normal', 'Alta', 'Crítica']), name='prb_prioridade_valida'),
            models.CheckConstraint(condition=models.Q(ciclo_atual__gte=1, versao__gte=1), name='prb_ciclo_versao_positivos'),
            models.CheckConstraint(condition=models.Q(causa_confirmada=False) | (~models.Q(diagnostico='') & ~models.Q(causa_raiz='')), name='prb_causa_com_diagnostico'),
            models.CheckConstraint(condition=~models.Q(estado__in=[RESOLVIDO, ENCERRADO]) | (models.Q(causa_confirmada=True) & ~models.Q(solucao='') & ~models.Q(validacao='')), name='prb_resolucao_completa'),
        ]

    def clean(self):
        super().clean()
        erros = {}
        for campo in ('titulo', 'descricao', 'sintoma', 'impacto'):
            setattr(self, campo, getattr(self, campo).strip())
            if campo != 'impacto' and not getattr(self, campo):
                erros[campo] = 'Preencha este campo.'
        if erros:
            raise ValidationError(erros)

    def __str__(self):
        return f'PRB #{self.pk} — {self.titulo}'


class EventoProblema(models.Model):
    problema = models.ForeignKey(Problema, on_delete=models.PROTECT, related_name='eventos')
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    acao = models.CharField(max_length=16)
    versao = models.PositiveIntegerField()
    criado_em = models.DateTimeField(default=timezone.now, editable=False)
    motivo = models.CharField(max_length=2000, blank=True)
    alteracoes = models.JSONField(default=dict)
    chamado = models.ForeignKey('helpdesk.Chamado', on_delete=models.PROTECT, null=True, blank=True)
    ativo = models.ForeignKey('helpdesk.Ativo', on_delete=models.PROTECT, null=True, blank=True)
    ativo_patrimonio = models.CharField(max_length=80, blank=True)
    ativo_nome = models.CharField(max_length=150, blank=True)

    class Meta:
        ordering = ['-versao', '-pk']
        constraints = [models.UniqueConstraint(fields=['problema', 'versao'], name='prb_evento_versao_unica')]


class NotaProblema(models.Model):
    problema = models.ForeignKey(Problema, on_delete=models.PROTECT, related_name='notas')
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    texto = models.TextField(max_length=10000)
    versao = models.PositiveIntegerField()
    criado_em = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ['-criado_em', '-pk']
        constraints = [models.UniqueConstraint(fields=['problema', 'versao'], name='prb_nota_versao_unica')]


class VinculoProblemaChamado(models.Model):
    problema = models.ForeignKey(Problema, on_delete=models.PROTECT, related_name='vinculos_chamados')
    chamado = models.ForeignKey('helpdesk.Chamado', on_delete=models.PROTECT, related_name='vinculos_problemas')
    ativo = models.BooleanField(default=True)
    atualizado_em = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ['pk']
        constraints = [models.UniqueConstraint(fields=['problema', 'chamado'], name='prb_chamado_par_unico')]


class VinculoProblemaAtivo(models.Model):
    problema = models.ForeignKey(Problema, on_delete=models.PROTECT, related_name='vinculos_ativos')
    ativo = models.ForeignKey('helpdesk.Ativo', on_delete=models.PROTECT, related_name='vinculos_problemas')
    vigente = models.BooleanField(default=True)
    patrimonio = models.CharField(max_length=80)
    nome = models.CharField(max_length=150)
    atualizado_em = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ['pk']
        constraints = [models.UniqueConstraint(fields=['problema', 'ativo'], name='prb_ativo_par_unico')]


class CicloProblema(InvestigacaoProblema):
    problema = models.ForeignKey(Problema, on_delete=models.PROTECT, related_name='ciclos')
    numero = models.PositiveIntegerField()
    resultado = models.CharField(max_length=16, choices=[(RESOLVIDO, 'Resolução'), (CANCELADO, 'Cancelamento')])
    equipe = models.ForeignKey('helpdesk.Equipe', on_delete=models.PROTECT, related_name='ciclos_problemas')
    equipe_nome = models.CharField(max_length=100)
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='ciclos_problemas')
    autor_nome = models.CharField(max_length=301)
    prioridade = models.CharField(max_length=20, choices=Problema.PRIORIDADES)
    sintoma = models.TextField(max_length=1000)
    impacto = models.TextField(max_length=2000, blank=True)
    motivo = models.CharField(max_length=500, blank=True)
    iniciado_em = models.DateTimeField()
    concluido_em = models.DateTimeField(default=timezone.now, editable=False)
    referencias = models.JSONField(default=dict)

    class Meta:
        ordering = ['-numero', '-pk']
        constraints = [
            models.UniqueConstraint(fields=['problema', 'numero'], name='prb_ciclo_numero_unico'),
            models.CheckConstraint(condition=models.Q(numero__gte=1), name='prb_resultado_numero_positivo'),
            models.CheckConstraint(condition=models.Q(resultado__in=[RESOLVIDO, CANCELADO]), name='prb_resultado_valido'),
            models.CheckConstraint(condition=models.Q(causa_confirmada=False) | (~models.Q(diagnostico='') & ~models.Q(causa_raiz='')), name='prb_ciclo_causa_valida'),
            models.CheckConstraint(condition=~models.Q(resultado=RESOLVIDO) | (models.Q(causa_confirmada=True) & ~models.Q(solucao='') & ~models.Q(validacao='')), name='prb_ciclo_solucao_completa'),
            models.CheckConstraint(condition=~models.Q(resultado=CANCELADO) | ~models.Q(motivo=''), name='prb_cancelamento_justificado'),
        ]
