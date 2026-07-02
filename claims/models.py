from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from base.models import TenantOwnedModel


class Claim(TenantOwnedModel):
    class Status(models.TextChoices):
        OPEN = 'open', 'Aberto'
        ANALYZING = 'analyzing', 'Em analise'
        APPROVED = 'approved', 'Aprovado'
        REJECTED = 'rejected', 'Rejeitado'
        PAID = 'paid', 'Indenizado'
        CLOSED = 'closed', 'Encerrado'
        CANCELLED = 'cancelled', 'Cancelado'

    policy = models.ForeignKey(
        'policies.Policy',
        on_delete=models.PROTECT,
        related_name='claims',
    )
    covered_item = models.ForeignKey(
        'policies.PolicyCoveredItem',
        on_delete=models.PROTECT,
        related_name='claims',
    )
    claim_number = models.CharField(max_length=40)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    opened_at = models.DateTimeField(default=timezone.now)
    event_date = models.DateField(null=True, blank=True)
    description = models.TextField()
    estimated_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    indemnified_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    ai_summary = models.TextField(blank=True)

    class Meta:
        ordering = ['-opened_at']
        constraints = [
            models.UniqueConstraint(
                fields=['brokerage', 'claim_number'],
                name='unique_claim_number_per_brokerage',
            ),
        ]
        indexes = [
            models.Index(fields=['brokerage', 'status']),
            models.Index(fields=['brokerage', 'policy']),
            models.Index(fields=['brokerage', 'covered_item']),
            models.Index(fields=['brokerage', 'opened_at']),
        ]

    def __str__(self):
        return self.claim_number

    def clean(self):
        super().clean()
        if not self.brokerage_id:
            return

        errors = {}
        if self.policy_id and self.policy.brokerage_id != self.brokerage_id:
            errors['policy'] = 'Apolice nao pertence a corretora atual.'
        if self.covered_item_id and self.covered_item.brokerage_id != self.brokerage_id:
            errors['covered_item'] = 'Item coberto nao pertence a corretora atual.'
        if self.policy_id and self.covered_item_id and self.covered_item.policy_id != self.policy_id:
            errors['covered_item'] = 'Item coberto nao pertence a apolice informada.'
        if errors:
            raise ValidationError(errors)
