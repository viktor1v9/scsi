from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from base.models import TenantOwnedModel


class AIAgentSession(TenantOwnedModel):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Ativa'
        ARCHIVED = 'archived', 'Arquivada'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ai_agent_sessions')
    title = models.CharField(max_length=160, default='Nova conversa')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['brokerage', 'user', 'status']),
            models.Index(fields=['brokerage', 'updated_at']),
        ]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.brokerage_id and self.user_id and not self.user.is_superuser:
            if not self.user.brokerage_memberships.filter(brokerage_id=self.brokerage_id, is_active=True).exists():
                raise ValidationError({'user': 'Usuario nao pertence a corretora atual.'})


class AIAgentMessage(TenantOwnedModel):
    class Role(models.TextChoices):
        USER = 'user', 'Usuario'
        ASSISTANT = 'assistant', 'Assistente'

    session = models.ForeignKey(AIAgentSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=Role.choices)
    content_markdown = models.TextField()

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['brokerage', 'session', 'created_at']),
            models.Index(fields=['brokerage', 'role']),
        ]

    def __str__(self):
        return f'{self.get_role_display()} - {self.session_id}'

    def clean(self):
        super().clean()
        if self.brokerage_id and self.session_id and self.session.brokerage_id != self.brokerage_id:
            raise ValidationError({'session': 'Sessao nao pertence a corretora atual.'})
