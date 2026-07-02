from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from base.models import TenantOwnedModel


class Pipeline(TenantOwnedModel):
    name = models.CharField(max_length=120)
    is_default = models.BooleanField(default=False)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['brokerage', 'name'],
                name='unique_pipeline_name_per_brokerage',
            ),
        ]
        indexes = [
            models.Index(fields=['brokerage', 'is_default']),
        ]

    def __str__(self):
        return self.name


class PipelineStage(TenantOwnedModel):
    pipeline = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name='stages')
    name = models.CharField(max_length=120)
    color = models.CharField(max_length=20, default='#0d6efd')
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['position', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['brokerage', 'pipeline', 'name'],
                name='unique_pipeline_stage_name_per_brokerage',
            ),
            models.UniqueConstraint(
                fields=['brokerage', 'pipeline', 'position'],
                name='unique_pipeline_stage_position_per_brokerage',
            ),
        ]
        indexes = [
            models.Index(fields=['brokerage', 'pipeline', 'position']),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.brokerage_id and self.pipeline_id and self.pipeline.brokerage_id != self.brokerage_id:
            raise ValidationError({'pipeline': 'Pipeline nao pertence a corretora atual.'})


class Deal(TenantOwnedModel):
    class Status(models.TextChoices):
        OPEN = 'open', 'Aberta'
        WON = 'won', 'Ganha'
        LOST = 'lost', 'Perdida'
        CANCELLED = 'cancelled', 'Cancelada'

    client = models.ForeignKey('clients.Client', on_delete=models.PROTECT, related_name='deals')
    proposal = models.ForeignKey(
        'proposals.Proposal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deals',
    )
    stage = models.ForeignKey(PipelineStage, on_delete=models.PROTECT, related_name='deals')
    title = models.CharField(max_length=160)
    value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    stage_changed_at = models.DateTimeField(default=timezone.now)
    ai_summary = models.TextField(blank=True)

    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['brokerage', 'stage']),
            models.Index(fields=['brokerage', 'client']),
            models.Index(fields=['brokerage', 'proposal']),
            models.Index(fields=['brokerage', 'status']),
            models.Index(fields=['brokerage', 'value']),
            models.Index(fields=['brokerage', 'stage_changed_at']),
        ]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if not self.brokerage_id:
            return

        errors = {}
        if self.client_id and self.client.brokerage_id != self.brokerage_id:
            errors['client'] = 'Cliente nao pertence a corretora atual.'
        if self.proposal_id and self.proposal.brokerage_id != self.brokerage_id:
            errors['proposal'] = 'Proposta nao pertence a corretora atual.'
        if self.stage_id and self.stage.brokerage_id != self.brokerage_id:
            errors['stage'] = 'Etapa nao pertence a corretora atual.'
        if errors:
            raise ValidationError(errors)
