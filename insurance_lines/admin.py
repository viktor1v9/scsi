from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin
from insurance_lines.models import Coverage, InsuranceLine


@admin.register(InsuranceLine)
class InsuranceLineAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'is_active', 'created_at']
    list_filter = [BrokerageListFilter, 'is_active', 'created_at', 'updated_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Coverage)
class CoverageAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'insurance_line', 'brokerage', 'created_at']
    list_filter = [BrokerageListFilter, ('insurance_line', admin.RelatedOnlyFieldListFilter), 'created_at', 'updated_at']
    search_fields = ['name', 'description', 'insurance_line__name']
    readonly_fields = ['created_at', 'updated_at']
