from django.contrib import admin

from reports.models import ReportExport


class TenantAdminMixin:
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)


@admin.register(ReportExport)
class ReportExportAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['id', 'brokerage', 'user', 'report_type', 'format', 'status', 'row_count', 'created_at']
    list_filter = ['brokerage', 'report_type', 'format', 'status']
    search_fields = ['user__email', 'original_name']
    readonly_fields = ['file', 'size', 'row_count', 'error_message', 'filters']
