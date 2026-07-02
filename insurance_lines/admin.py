from django.contrib import admin

from insurance_lines.models import Coverage, InsuranceLine


class TenantAdminMixin:
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)


@admin.register(InsuranceLine)
class InsuranceLineAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'is_active', 'created_at']
    list_filter = ['brokerage', 'is_active']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Coverage)
class CoverageAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'insurance_line', 'brokerage', 'created_at']
    list_filter = ['brokerage', 'insurance_line']
    search_fields = ['name', 'description', 'insurance_line__name']
    readonly_fields = ['created_at', 'updated_at']
