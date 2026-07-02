from django.contrib import admin

from proposals.models import Proposal, ProposalCoveredItem


class ProposalCoveredItemInline(admin.TabularInline):
    model = ProposalCoveredItem
    extra = 0
    fields = ['brokerage', 'item_type', 'description']


class TenantAdminMixin:
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)


@admin.register(Proposal)
class ProposalAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['id', 'brokerage', 'client', 'insurer', 'insurance_line', 'status', 'premium_amount', 'created_at']
    list_filter = ['brokerage', 'status', 'insurer', 'insurance_line']
    search_fields = ['client__name', 'insurer__name', 'insurance_line__name']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [ProposalCoveredItemInline]


@admin.register(ProposalCoveredItem)
class ProposalCoveredItemAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['proposal', 'brokerage', 'item_type', 'created_at']
    list_filter = ['brokerage', 'item_type']
    search_fields = ['description', 'proposal__client__name']
    readonly_fields = ['created_at', 'updated_at']
