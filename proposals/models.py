from django.core.exceptions import ValidationError
from django.db import models

from base.models import TenantOwnedModel


class Proposal(TenantOwnedModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Rascunho'
        QUOTED = 'quoted', 'Cotada'
        SENT = 'sent', 'Enviada ao cliente'
        NEGOTIATING = 'negotiating', 'Em negociacao'
        APPROVED = 'approved', 'Aprovada'
        REJECTED = 'rejected', 'Rejeitada'
        CONVERTED = 'converted', 'Convertida em apolice'
        CANCELLED = 'cancelled', 'Cancelada'

    client = models.ForeignKey(
        'clients.Client',
        on_delete=models.PROTECT,
        related_name='proposals',
    )
    insurer = models.ForeignKey(
        'insurers.Insurer',
        on_delete=models.PROTECT,
        related_name='proposals',
    )
    insurance_line = models.ForeignKey(
        'insurance_lines.InsuranceLine',
        on_delete=models.PROTECT,
        related_name='proposals',
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    premium_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    commission_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    proposed_start_date = models.DateField(null=True, blank=True)
    proposed_end_date = models.DateField(null=True, blank=True)
    observations = models.TextField(blank=True)
    ai_summary = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['brokerage', 'status']),
            models.Index(fields=['brokerage', 'client']),
            models.Index(fields=['brokerage', 'insurer']),
            models.Index(fields=['brokerage', 'insurance_line']),
            models.Index(fields=['brokerage', 'created_at']),
        ]

    def __str__(self):
        return f'Proposta #{self.pk or "nova"} - {self.client}'

    def clean(self):
        super().clean()
        if not self.brokerage_id:
            return

        related_objects = [
            ('client', 'Cliente'),
            ('insurer', 'Seguradora'),
            ('insurance_line', 'Ramo de seguro'),
        ]
        errors = {}
        for field_name, label in related_objects:
            related = getattr(self, field_name, None)
            if related and related.brokerage_id != self.brokerage_id:
                errors[field_name] = f'{label} nao pertence a corretora atual.'
        if errors:
            raise ValidationError(errors)


class ProposalCoveredItem(TenantOwnedModel):
    class ItemType(models.TextChoices):
        VEHICLE = 'vehicle', 'Automovel'
        PROPERTY = 'property', 'Imovel'
        PERSON = 'person', 'Pessoa'
        FLEET = 'fleet', 'Frota'
        TRAVEL = 'travel', 'Viagem'
        OTHER = 'other', 'Outro'

    proposal = models.ForeignKey(
        Proposal,
        on_delete=models.CASCADE,
        related_name='covered_items',
    )
    item_type = models.CharField(max_length=20, choices=ItemType.choices)
    description = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['brokerage', 'proposal']),
            models.Index(fields=['brokerage', 'item_type']),
        ]

    def __str__(self):
        return f'{self.get_item_type_display()} - {self.proposal_id}'

    def clean(self):
        super().clean()
        if self.brokerage_id and self.proposal_id and self.proposal.brokerage_id != self.brokerage_id:
            raise ValidationError({'proposal': 'Proposta nao pertence a corretora atual.'})
