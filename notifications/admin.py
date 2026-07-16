from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin
from notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['title', 'brokerage', 'user', 'status', 'level', 'created_at']
    list_filter = [BrokerageListFilter, 'status', 'level', 'created_at', 'updated_at']
    search_fields = ['title', 'message', 'user__email', 'user__first_name', 'user__last_name', 'brokerage__name', 'brokerage__cnpj']
    readonly_fields = ['created_at', 'updated_at']
