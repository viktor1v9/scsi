from django.contrib import admin

from insurers.models import Insurer


@admin.register(Insurer)
class InsurerAdmin(admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'cnpj', 'contact_email', 'phone', 'created_at']
    list_filter = ['brokerage']
    search_fields = ['name', 'cnpj', 'contact_email', 'phone']
    readonly_fields = ['created_at', 'updated_at']

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)
