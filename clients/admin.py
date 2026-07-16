from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin
from clients.models import Client


@admin.register(Client)
class ClientAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'type', 'document', 'status', 'created_at']
    list_filter = [BrokerageListFilter, 'type', 'status', 'created_at', 'updated_at']
    search_fields = ['name', 'document', 'email', 'phone']
    readonly_fields = ['created_at', 'updated_at']
