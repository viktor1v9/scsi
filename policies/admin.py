from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin, TenantInlineMixin
from policies.models import Endorsement, Policy, PolicyCoveredItem, Renewal


class PolicyCoveredItemInline(TenantInlineMixin, admin.TabularInline):
    model = PolicyCoveredItem
    extra = 0
    fields = ['brokerage', 'source_proposal_item', 'item_type', 'description']


@admin.register(Policy)
class PolicyAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['policy_number', 'brokerage', 'client', 'insurer', 'status', 'start_date', 'end_date']
    list_filter = [
        BrokerageListFilter,
        'status',
        ('insurer', admin.RelatedOnlyFieldListFilter),
        ('insurance_line', admin.RelatedOnlyFieldListFilter),
        'start_date',
        'end_date',
        'created_at',
        'updated_at',
    ]
    search_fields = [
        'policy_number',
        'client__name',
        'client__document',
        'insurer__name',
        'insurer__cnpj',
        'proposal__client__name',
        'proposal__client__document',
    ]
    readonly_fields = ['created_at', 'updated_at']
    inlines = [PolicyCoveredItemInline]


@admin.register(PolicyCoveredItem)
class PolicyCoveredItemAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['policy', 'brokerage', 'item_type', 'source_proposal_item', 'created_at']
    list_filter = [BrokerageListFilter, 'item_type', 'created_at', 'updated_at']
    search_fields = ['description', 'policy__policy_number', 'policy__client__name', 'policy__client__document']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Endorsement)
class EndorsementAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['policy', 'brokerage', 'type', 'status', 'effective_date', 'created_at']
    list_filter = [BrokerageListFilter, 'type', 'status', 'effective_date', 'created_at', 'updated_at']
    search_fields = ['policy__policy_number', 'policy__client__name', 'policy__client__document', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Renewal)
class RenewalAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['policy', 'brokerage', 'status', 'due_date', 'new_proposal', 'created_at']
    list_filter = [BrokerageListFilter, 'status', 'due_date', 'created_at', 'updated_at']
    search_fields = ['policy__policy_number', 'policy__client__name', 'policy__client__document', 'notes']
    readonly_fields = ['created_at', 'updated_at']
