from django.contrib import admin

from ai_agents.models import AIAgentMessage, AIAgentSession
from base.admin import BrokerageListFilter, TenantAdminMixin, TenantInlineMixin


class AIAgentMessageInline(TenantInlineMixin, admin.TabularInline):
    model = AIAgentMessage
    extra = 0
    fields = ['brokerage', 'role', 'content_markdown', 'created_at']
    readonly_fields = ['created_at']


@admin.register(AIAgentSession)
class AIAgentSessionAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['title', 'brokerage', 'user', 'status', 'updated_at']
    list_filter = [BrokerageListFilter, 'status', 'created_at', 'updated_at']
    search_fields = ['title', 'user__email', 'user__first_name', 'user__last_name', 'brokerage__name', 'brokerage__cnpj']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [AIAgentMessageInline]


@admin.register(AIAgentMessage)
class AIAgentMessageAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['session', 'brokerage', 'role', 'created_at']
    list_filter = [BrokerageListFilter, 'role', 'created_at', 'updated_at']
    search_fields = ['session__title', 'session__user__email', 'content_markdown', 'brokerage__name', 'brokerage__cnpj']
    readonly_fields = ['created_at', 'updated_at']
