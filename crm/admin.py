from django.contrib import admin

from crm.models import Deal, Pipeline, PipelineStage


class TenantAdminMixin:
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)


class PipelineStageInline(admin.TabularInline):
    model = PipelineStage
    extra = 0
    fields = ['brokerage', 'name', 'color', 'position']


@admin.register(Pipeline)
class PipelineAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'is_default', 'created_at']
    list_filter = ['brokerage', 'is_default']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [PipelineStageInline]


@admin.register(PipelineStage)
class PipelineStageAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'pipeline', 'brokerage', 'color', 'position']
    list_filter = ['brokerage', 'pipeline']
    search_fields = ['name', 'pipeline__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Deal)
class DealAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['title', 'brokerage', 'client', 'stage', 'value', 'status', 'stage_changed_at']
    list_filter = ['brokerage', 'stage', 'status']
    search_fields = ['title', 'client__name']
    readonly_fields = ['created_at', 'updated_at', 'stage_changed_at']
