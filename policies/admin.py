from django.contrib import admin

from policies.models import Endorsement, Policy, PolicyCoveredItem, Renewal


class PolicyCoveredItemInline(admin.TabularInline):
    model = PolicyCoveredItem
    extra = 0
    fields = ['brokerage', 'source_proposal_item', 'item_type', 'description']


class TenantAdminMixin:
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)


@admin.register(Policy)
class PolicyAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['policy_number', 'brokerage', 'client', 'insurer', 'status', 'start_date', 'end_date']
    list_filter = ['brokerage', 'status', 'insurer', 'insurance_line']
    search_fields = ['policy_number', 'client__name', 'insurer__name']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [PolicyCoveredItemInline]


@admin.register(PolicyCoveredItem)
class PolicyCoveredItemAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['policy', 'brokerage', 'item_type', 'source_proposal_item', 'created_at']
    list_filter = ['brokerage', 'item_type']
    search_fields = ['description', 'policy__policy_number']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Endorsement)
class EndorsementAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['policy', 'brokerage', 'type', 'status', 'effective_date', 'created_at']
    list_filter = ['brokerage', 'type', 'status']
    search_fields = ['policy__policy_number', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Renewal)
class RenewalAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['policy', 'brokerage', 'status', 'due_date', 'new_proposal', 'created_at']
    list_filter = ['brokerage', 'status', 'due_date']
    search_fields = ['policy__policy_number', 'notes']
    readonly_fields = ['created_at', 'updated_at']
