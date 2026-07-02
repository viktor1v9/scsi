from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models

from base.models import TenantOwnedModel


class Agent(TenantOwnedModel):
    class AgentType(models.TextChoices):
        PERSON = 'person', 'Pessoa fisica'
        COMPANY = 'company', 'Pessoa juridica'

    name = models.CharField(max_length=150)
    type = models.CharField(max_length=20, choices=AgentType.choices)
    document = models.CharField(max_length=20)
    default_commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(fields=['brokerage', 'document'], name='unique_agent_document_per_brokerage'),
        ]
        indexes = [models.Index(fields=['brokerage', 'name'])]

    def __str__(self):
        return self.name


class Producer(TenantOwnedModel):
    agent = models.ForeignKey(
        Agent,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='producers',
    )
    name = models.CharField(max_length=150)
    document = models.CharField(max_length=20)
    default_commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(fields=['brokerage', 'document'], name='unique_producer_document_per_brokerage'),
        ]
        indexes = [
            models.Index(fields=['brokerage', 'agent']),
            models.Index(fields=['brokerage', 'name']),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.brokerage_id and self.agent_id and self.agent.brokerage_id != self.brokerage_id:
            raise ValidationError({'agent': 'Agente nao pertence a corretora atual.'})


class Commission(TenantOwnedModel):
    class Status(models.TextChoices):
        ESTIMATED = 'estimated', 'Estimada'
        CONFIRMED = 'confirmed', 'Confirmada'
        RECEIVED = 'received', 'Recebida'
        PARTIALLY_PAID = 'partially_paid', 'Repasses parciais'
        PAID = 'paid', 'Paga'
        CANCELLED = 'cancelled', 'Cancelada'

    policy = models.ForeignKey(
        'policies.Policy',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='commissions',
    )
    proposal = models.ForeignKey(
        'proposals.Proposal',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='commissions',
    )
    premium_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    gross_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    brokerage_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ESTIMATED)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['brokerage', 'status']),
            models.Index(fields=['brokerage', 'policy']),
            models.Index(fields=['brokerage', 'proposal']),
        ]

    def __str__(self):
        return f'Comissao #{self.pk or "nova"}'

    def clean(self):
        super().clean()
        errors = {}
        if not self.policy_id and not self.proposal_id:
            errors['proposal'] = 'Informe proposta ou apolice para a comissao.'
        if self.brokerage_id and self.policy_id and self.policy.brokerage_id != self.brokerage_id:
            errors['policy'] = 'Apolice nao pertence a corretora atual.'
        if self.brokerage_id and self.proposal_id and self.proposal.brokerage_id != self.brokerage_id:
            errors['proposal'] = 'Proposta nao pertence a corretora atual.'
        if errors:
            raise ValidationError(errors)

    def calculate_gross_amount(self):
        return (self.premium_amount * self.commission_rate / Decimal('100')).quantize(Decimal('0.01'))

    def save(self, *args, **kwargs):
        self.gross_amount = self.calculate_gross_amount()
        super().save(*args, **kwargs)

    def recalculate_brokerage_amount(self):
        total_splits = sum(split.amount for split in self.splits.all())
        self.brokerage_amount = self.gross_amount - total_splits
        self.save(update_fields=['gross_amount', 'brokerage_amount', 'updated_at'])


class CommissionSplit(TenantOwnedModel):
    class RecipientType(models.TextChoices):
        AGENT = 'agent', 'Agente'
        PRODUCER = 'producer', 'Produtor'

    commission = models.ForeignKey(Commission, on_delete=models.CASCADE, related_name='splits')
    recipient_type = models.CharField(max_length=20, choices=RecipientType.choices)
    agent = models.ForeignKey(Agent, on_delete=models.PROTECT, null=True, blank=True, related_name='commission_splits')
    producer = models.ForeignKey(Producer, on_delete=models.PROTECT, null=True, blank=True, related_name='commission_splits')
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    class Meta:
        ordering = ['recipient_type', 'id']
        indexes = [
            models.Index(fields=['brokerage', 'commission']),
            models.Index(fields=['brokerage', 'agent']),
            models.Index(fields=['brokerage', 'producer']),
        ]

    def __str__(self):
        return f'{self.get_recipient_type_display()} - {self.amount}'

    def clean(self):
        super().clean()
        errors = {}
        if self.brokerage_id and self.commission_id and self.commission.brokerage_id != self.brokerage_id:
            errors['commission'] = 'Comissao nao pertence a corretora atual.'
        if self.recipient_type == self.RecipientType.AGENT and not self.agent_id:
            errors['agent'] = 'Informe o agente do repasse.'
        if self.recipient_type == self.RecipientType.PRODUCER and not self.producer_id:
            errors['producer'] = 'Informe o produtor do repasse.'
        if self.agent_id and self.agent.brokerage_id != self.brokerage_id:
            errors['agent'] = 'Agente nao pertence a corretora atual.'
        if self.producer_id and self.producer.brokerage_id != self.brokerage_id:
            errors['producer'] = 'Produtor nao pertence a corretora atual.'
        if errors:
            raise ValidationError(errors)

    def calculate_amount(self):
        if not self.commission_id:
            return self.amount
        return (self.commission.gross_amount * self.rate / Decimal('100')).quantize(Decimal('0.01'))

    def save(self, *args, **kwargs):
        if self.rate and not self.amount:
            self.amount = self.calculate_amount()
        super().save(*args, **kwargs)
