from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin
from claims.models import Claim


@admin.register(Claim)
class ClaimAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['claim_number', 'brokerage', 'policy', 'covered_item', 'status', 'opened_at']
    list_filter = [BrokerageListFilter, 'status', 'opened_at', 'event_date', 'created_at', 'updated_at']
    search_fields = [
        'claim_number',
        'description',
        'policy__policy_number',
        'policy__client__name',
        'policy__client__document',
    ]
    readonly_fields = ['created_at', 'updated_at']
