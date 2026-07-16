from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin, TenantInlineMixin
from proposals.models import Proposal, ProposalCoveredItem


class ProposalCoveredItemInline(TenantInlineMixin, admin.TabularInline):
    model = ProposalCoveredItem
    extra = 0
    fields = ['brokerage', 'item_type', 'description']


@admin.register(Proposal)
class ProposalAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['id', 'brokerage', 'client', 'insurer', 'insurance_line', 'status', 'premium_amount', 'created_at']
    list_filter = [
        BrokerageListFilter,
        'status',
        ('insurer', admin.RelatedOnlyFieldListFilter),
        ('insurance_line', admin.RelatedOnlyFieldListFilter),
        'proposed_start_date',
        'proposed_end_date',
        'created_at',
        'updated_at',
    ]
    search_fields = [
        '=id',
        'client__name',
        'client__document',
        'insurer__name',
        'insurer__cnpj',
        'insurance_line__name',
    ]
    readonly_fields = ['created_at', 'updated_at']
    inlines = [ProposalCoveredItemInline]


@admin.register(ProposalCoveredItem)
class ProposalCoveredItemAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['proposal', 'brokerage', 'item_type', 'created_at']
    list_filter = [BrokerageListFilter, 'item_type', 'created_at', 'updated_at']
    search_fields = ['description', 'proposal__client__name', 'proposal__client__document']
    readonly_fields = ['created_at', 'updated_at']
