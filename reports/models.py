from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.db import models

from base.models import TenantOwnedModel


def protected_report_upload_to(instance, filename):
    suffix = Path(filename).suffix.lower()
    internal_name = f'{uuid4().hex}{suffix}'
    return f'protected/brokerages/{instance.brokerage_id}/reports/{instance.report_type}/{internal_name}'


class ReportExport(TenantOwnedModel):
    class ReportType(models.TextChoices):
        GENERAL = 'general', 'Gestao geral'
        PROPOSALS = 'proposals', 'Propostas'
        POLICIES = 'policies', 'Apolices'
        CLAIMS = 'claims', 'Sinistros'
        RENEWALS = 'renewals', 'Renovacoes'
        COMMISSIONS = 'commissions', 'Comissoes'
        SPLITS = 'splits', 'Repasses'
        CRM = 'crm', 'CRM/funil'

    class Format(models.TextChoices):
        CSV = 'csv', 'CSV'
        PDF = 'pdf', 'PDF'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pendente'
        PROCESSING = 'processing', 'Processando'
        COMPLETED = 'completed', 'Concluido'
        FAILED = 'failed', 'Falhou'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='report_exports')
    report_type = models.CharField(max_length=30, choices=ReportType.choices)
    format = models.CharField(max_length=10, choices=Format.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    file = models.FileField(upload_to=protected_report_upload_to, blank=True)
    original_name = models.CharField(max_length=255, blank=True)
    mime_type = models.CharField(max_length=120, blank=True)
    size = models.PositiveIntegerField(default=0)
    filters = models.JSONField(default=dict, blank=True)
    row_count = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['brokerage', 'report_type']),
            models.Index(fields=['brokerage', 'format']),
            models.Index(fields=['brokerage', 'status']),
            models.Index(fields=['brokerage', 'created_at']),
        ]

    def __str__(self):
        return f'{self.get_report_type_display()} {self.get_format_display()} #{self.pk or "novo"}'
