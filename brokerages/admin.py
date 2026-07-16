from django.contrib import admin

from base.admin import get_user_brokerages
from brokerages.models import Brokerage


@admin.register(Brokerage)
class BrokerageAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'plan', 'is_active', 'created_at']
    list_filter = ['plan', 'is_active', 'created_at', 'updated_at']
    search_fields = ['name', 'legal_name', 'cnpj', 'slug']
    prepopulated_fields = {'slug': ['name']}
    readonly_fields = ['created_at', 'updated_at']

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        return queryset.filter(id__in=get_user_brokerages(request.user).values('id'))
