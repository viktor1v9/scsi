from django.contrib import admin

from commissions.models import Agent, Commission, CommissionSplit, Producer


class TenantAdminMixin:
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)


@admin.register(Agent)
class AgentAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'type', 'document', 'default_commission_rate']
    list_filter = ['brokerage', 'type']
    search_fields = ['name', 'document']


@admin.register(Producer)
class ProducerAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'agent', 'document', 'default_commission_rate']
    list_filter = ['brokerage', 'agent']
    search_fields = ['name', 'document']


class CommissionSplitInline(admin.TabularInline):
    model = CommissionSplit
    extra = 0


@admin.register(Commission)
class CommissionAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['id', 'brokerage', 'proposal', 'policy', 'status', 'premium_amount', 'commission_rate', 'gross_amount', 'brokerage_amount']
    list_filter = ['brokerage', 'status']
    search_fields = ['proposal__client__name', 'policy__policy_number']
    inlines = [CommissionSplitInline]


@admin.register(CommissionSplit)
class CommissionSplitAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['commission', 'brokerage', 'recipient_type', 'agent', 'producer', 'rate', 'amount']
    list_filter = ['brokerage', 'recipient_type']
