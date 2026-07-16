from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin, TenantInlineMixin
from commissions.models import Agent, Commission, CommissionSplit, Producer


@admin.register(Agent)
class AgentAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'type', 'document', 'default_commission_rate', 'created_at']
    list_filter = [BrokerageListFilter, 'type', 'created_at', 'updated_at']
    search_fields = ['name', 'document']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Producer)
class ProducerAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'agent', 'document', 'default_commission_rate', 'created_at']
    list_filter = [BrokerageListFilter, ('agent', admin.RelatedOnlyFieldListFilter), 'created_at', 'updated_at']
    search_fields = ['name', 'document', 'agent__name', 'agent__document']
    readonly_fields = ['created_at', 'updated_at']


class CommissionSplitInline(TenantInlineMixin, admin.TabularInline):
    model = CommissionSplit
    extra = 0


@admin.register(Commission)
class CommissionAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['id', 'brokerage', 'proposal', 'policy', 'status', 'premium_amount', 'commission_rate', 'gross_amount', 'brokerage_amount']
    list_filter = [BrokerageListFilter, 'status', 'created_at', 'updated_at']
    search_fields = [
        '=id',
        'proposal__client__name',
        'proposal__client__document',
        'policy__policy_number',
        'policy__client__name',
        'policy__client__document',
    ]
    readonly_fields = ['gross_amount', 'brokerage_amount', 'created_at', 'updated_at']
    inlines = [CommissionSplitInline]


@admin.register(CommissionSplit)
class CommissionSplitAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['commission', 'brokerage', 'recipient_type', 'agent', 'producer', 'rate', 'amount']
    list_filter = [BrokerageListFilter, 'recipient_type', 'created_at', 'updated_at']
    search_fields = [
        'commission__policy__policy_number',
        'commission__proposal__client__name',
        'commission__proposal__client__document',
        'agent__name',
        'agent__document',
        'producer__name',
        'producer__document',
    ]
    readonly_fields = ['created_at', 'updated_at']
