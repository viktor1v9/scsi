from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models

from base.models import TenantOwnedModel


def protected_upload_to(instance, filename):
    suffix = Path(filename).suffix.lower()
    entity_type = instance.content_type.model if instance.content_type_id else 'object'
    object_id = instance.object_id or 'pending'
    internal_name = f'{uuid4().hex}{suffix}'
    return f'protected/brokerages/{instance.brokerage_id}/{entity_type}/{object_id}/{internal_name}'


class Attachment(TenantOwnedModel):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    content_type = models.ForeignKey(ContentType, on_delete=models.PROTECT)
    object_id = models.PositiveBigIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    file = models.FileField(upload_to=protected_upload_to)
    original_name = models.CharField(max_length=255)
    mime_type = models.CharField(max_length=120, blank=True)
    size = models.PositiveIntegerField()
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='attachments',
    )

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['brokerage', 'content_type', 'object_id']),
            models.Index(fields=['brokerage', 'created_at']),
        ]

    def __str__(self):
        return self.original_name
