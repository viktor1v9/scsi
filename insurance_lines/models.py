from django.db import models

from base.models import TenantOwnedModel


class InsuranceLine(TenantOwnedModel):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['brokerage', 'name'],
                name='unique_insurance_line_name_per_brokerage',
            ),
        ]
        indexes = [
            models.Index(fields=['brokerage', 'is_active']),
            models.Index(fields=['brokerage', 'name']),
        ]

    def __str__(self):
        return self.name


class Coverage(TenantOwnedModel):
    insurance_line = models.ForeignKey(
        InsuranceLine,
        on_delete=models.CASCADE,
        related_name='coverages',
    )
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['insurance_line__name', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['brokerage', 'insurance_line', 'name'],
                name='unique_coverage_name_per_line_brokerage',
            ),
        ]
        indexes = [
            models.Index(fields=['brokerage', 'insurance_line']),
            models.Index(fields=['brokerage', 'name']),
        ]

    def __str__(self):
        return self.name
