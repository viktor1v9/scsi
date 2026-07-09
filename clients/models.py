from django.db import models

from base.models import TenantOwnedModel


class Client(TenantOwnedModel):
    class ClientType(models.TextChoices):
        PERSON = 'person', 'Pessoa fisica'
        COMPANY = 'company', 'Pessoa juridica'

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Ativo'
        INACTIVE = 'inactive', 'Inativo'
        PROSPECT = 'prospect', 'Prospect'

    type = models.CharField(max_length=20, choices=ClientType.choices)
    name = models.CharField(max_length=150)
    document = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    ai_summary = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['brokerage', 'document'],
                name='unique_client_document_per_brokerage',
            ),
        ]
        indexes = [
            models.Index(fields=['brokerage', 'status']),
            models.Index(fields=['brokerage', 'name']),
        ]

    def __str__(self):
        return self.name
