from django.contrib import admin

from clients.models import Client


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'type', 'document', 'status', 'created_at']
    list_filter = ['brokerage', 'type', 'status']
    search_fields = ['name', 'document', 'email', 'phone']
    readonly_fields = ['created_at', 'updated_at']

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)
