from django.core.exceptions import ValidationError
from django.db import models

from base.models import TenantOwnedModel
from proposals.models import ProposalCoveredItem


class Policy(TenantOwnedModel):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Ativa'
        PENDING = 'pending', 'Pendente'
        CANCELLED = 'cancelled', 'Cancelada'
        EXPIRED = 'expired', 'Expirada'

    proposal = models.OneToOneField(
        'proposals.Proposal',
        on_delete=models.PROTECT,
        related_name='policy',
    )
    client = models.ForeignKey(
        'clients.Client',
        on_delete=models.PROTECT,
        related_name='policies',
    )
    insurer = models.ForeignKey(
        'insurers.Insurer',
        on_delete=models.PROTECT,
        related_name='policies',
    )
    insurance_line = models.ForeignKey(
        'insurance_lines.InsuranceLine',
        on_delete=models.PROTECT,
        related_name='policies',
    )
    policy_number = models.CharField(max_length=40)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    premium_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    commission_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    ai_summary = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['brokerage', 'policy_number'],
                name='unique_policy_number_per_brokerage',
            ),
        ]
        indexes = [
            models.Index(fields=['brokerage', 'status']),
            models.Index(fields=['brokerage', 'client']),
            models.Index(fields=['brokerage', 'insurer']),
            models.Index(fields=['brokerage', 'insurance_line']),
            models.Index(fields=['brokerage', 'end_date']),
        ]

    def __str__(self):
        return self.policy_number

    def clean(self):
        super().clean()
        if not self.brokerage_id:
            return

        related_objects = [
            ('proposal', 'Proposta'),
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


class PolicyCoveredItem(TenantOwnedModel):
    policy = models.ForeignKey(
        Policy,
        on_delete=models.CASCADE,
        related_name='covered_items',
    )
    source_proposal_item = models.ForeignKey(
        'proposals.ProposalCoveredItem',
        on_delete=models.PROTECT,
        related_name='policy_items',
    )
    item_type = models.CharField(max_length=20, choices=ProposalCoveredItem.ItemType.choices)
    description = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['brokerage', 'policy']),
            models.Index(fields=['brokerage', 'source_proposal_item']),
            models.Index(fields=['brokerage', 'item_type']),
        ]

    def __str__(self):
        return f'{self.item_type} - {self.policy_id}'

    def clean(self):
        super().clean()
        errors = {}
        if self.brokerage_id and self.policy_id and self.policy.brokerage_id != self.brokerage_id:
            errors['policy'] = 'Apolice nao pertence a corretora atual.'
        if (
            self.brokerage_id
            and self.source_proposal_item_id
            and self.source_proposal_item.brokerage_id != self.brokerage_id
        ):
            errors['source_proposal_item'] = 'Item de proposta nao pertence a corretora atual.'
        if errors:
            raise ValidationError(errors)


class Endorsement(TenantOwnedModel):
    class Type(models.TextChoices):
        ITEM_INCLUSION = 'item_inclusion', 'Inclusao de item'
        ITEM_REMOVAL = 'item_removal', 'Remocao de item'
        REGISTRATION_CHANGE = 'registration_change', 'Alteracao cadastral'
        COVERAGE_CHANGE = 'coverage_change', 'Alteracao de cobertura'
        TERM_CHANGE = 'term_change', 'Alteracao de vigencia'
        FINANCIAL_CHANGE = 'financial_change', 'Alteracao financeira'

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Rascunho'
        REQUESTED = 'requested', 'Solicitado'
        APPROVED = 'approved', 'Aprovado'
        REJECTED = 'rejected', 'Rejeitado'
        APPLIED = 'applied', 'Aplicado'
        CANCELLED = 'cancelled', 'Cancelado'

    policy = models.ForeignKey(Policy, on_delete=models.PROTECT, related_name='endorsements')
    type = models.CharField(max_length=30, choices=Type.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    effective_date = models.DateField(null=True, blank=True)
    description = models.TextField()

    class Meta:
        ordering = ['-effective_date', '-created_at']
        indexes = [
            models.Index(fields=['brokerage', 'policy']),
            models.Index(fields=['brokerage', 'status']),
            models.Index(fields=['brokerage', 'type']),
        ]

    def __str__(self):
        return f'{self.get_type_display()} - {self.policy}'

    def clean(self):
        super().clean()
        if self.brokerage_id and self.policy_id and self.policy.brokerage_id != self.brokerage_id:
            raise ValidationError({'policy': 'Apolice nao pertence a corretora atual.'})


class Renewal(TenantOwnedModel):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pendente'
        CONTACTED = 'contacted', 'Contato realizado'
        NEGOTIATING = 'negotiating', 'Em negociacao'
        RENEWED = 'renewed', 'Renovada'
        LOST = 'lost', 'Perdida'
        CANCELLED = 'cancelled', 'Cancelada'

    policy = models.ForeignKey(Policy, on_delete=models.PROTECT, related_name='renewals')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    due_date = models.DateField()
    new_proposal = models.ForeignKey(
        'proposals.Proposal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='renewals',
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['due_date']
        indexes = [
            models.Index(fields=['brokerage', 'policy']),
            models.Index(fields=['brokerage', 'status']),
            models.Index(fields=['brokerage', 'due_date']),
        ]

    def __str__(self):
        return f'Renovacao {self.policy} - {self.due_date}'

    def clean(self):
        super().clean()
        errors = {}
        if self.brokerage_id and self.policy_id and self.policy.brokerage_id != self.brokerage_id:
            errors['policy'] = 'Apolice nao pertence a corretora atual.'
        if self.brokerage_id and self.new_proposal_id and self.new_proposal.brokerage_id != self.brokerage_id:
            errors['new_proposal'] = 'Nova proposta nao pertence a corretora atual.'
        if errors:
            raise ValidationError(errors)
