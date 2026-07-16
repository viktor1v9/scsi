from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin
from insurers.models import Insurer


@admin.register(Insurer)
class InsurerAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'cnpj', 'contact_email', 'phone', 'created_at']
    list_filter = [BrokerageListFilter, 'created_at', 'updated_at']
    search_fields = ['name', 'cnpj', 'contact_email', 'phone']
    readonly_fields = ['created_at', 'updated_at']
