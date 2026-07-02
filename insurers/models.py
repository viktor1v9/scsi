from django.db import models

from base.models import TenantOwnedModel


class Insurer(TenantOwnedModel):
    name = models.CharField(max_length=150)
    cnpj = models.CharField(max_length=18)
    contact_email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['brokerage', 'cnpj'],
                name='unique_insurer_cnpj_per_brokerage',
            ),
        ]
        indexes = [
            models.Index(fields=['brokerage', 'name']),
        ]

    def __str__(self):
        return self.name
