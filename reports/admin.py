from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin
from reports.models import ReportExport


@admin.register(ReportExport)
class ReportExportAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['id', 'brokerage', 'user', 'report_type', 'format', 'status', 'row_count', 'created_at']
    list_filter = [BrokerageListFilter, 'report_type', 'format', 'status', 'created_at', 'updated_at']
    search_fields = ['=id', 'user__email', 'user__first_name', 'user__last_name', 'original_name', 'brokerage__name', 'brokerage__cnpj']
    readonly_fields = ['file', 'size', 'row_count', 'error_message', 'filters', 'created_at', 'updated_at']
