from django.conf import settings
from django.db import models
from django.urls import reverse

from base.models import TenantOwnedModel


class Notification(TenantOwnedModel):
    class Status(models.TextChoices):
        UNREAD = 'unread', 'Nao lida'
        READ = 'read', 'Lida'
        ARCHIVED = 'archived', 'Arquivada'

    class Level(models.TextChoices):
        INFO = 'info', 'Informacao'
        SUCCESS = 'success', 'Sucesso'
        WARNING = 'warning', 'Aviso'
        ERROR = 'error', 'Erro'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=160)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNREAD)
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.INFO)
    link_url = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['brokerage', 'user', 'status']),
            models.Index(fields=['brokerage', 'created_at']),
        ]

    def __str__(self):
        return self.title

    def get_open_url(self):
        return reverse('notification_open', kwargs={'pk': self.pk})

    def mark_as_read(self):
        if self.status != self.Status.READ:
            self.status = self.Status.READ
            self.save(update_fields=['status', 'updated_at'])
