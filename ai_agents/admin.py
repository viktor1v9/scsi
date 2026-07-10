from django.contrib import admin

from ai_agents.models import AIAgentMessage, AIAgentSession


class TenantAdminMixin:
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)


class AIAgentMessageInline(admin.TabularInline):
    model = AIAgentMessage
    extra = 0
    fields = ['role', 'content_markdown', 'created_at']
    readonly_fields = ['created_at']


@admin.register(AIAgentSession)
class AIAgentSessionAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['title', 'brokerage', 'user', 'status', 'updated_at']
    list_filter = ['brokerage', 'status']
    search_fields = ['title', 'user__email']
    inlines = [AIAgentMessageInline]


@admin.register(AIAgentMessage)
class AIAgentMessageAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['session', 'brokerage', 'role', 'created_at']
    list_filter = ['brokerage', 'role']
    search_fields = ['session__title', 'content_markdown']
