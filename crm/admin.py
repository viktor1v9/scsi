from django.contrib import admin

from base.admin import BrokerageListFilter, TenantAdminMixin, TenantInlineMixin
from crm.models import Deal, Pipeline, PipelineStage


class PipelineStageInline(TenantInlineMixin, admin.TabularInline):
    model = PipelineStage
    extra = 0
    fields = ['brokerage', 'name', 'color', 'position']


@admin.register(Pipeline)
class PipelineAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'brokerage', 'is_default', 'created_at']
    list_filter = [BrokerageListFilter, 'is_default', 'created_at', 'updated_at']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [PipelineStageInline]


@admin.register(PipelineStage)
class PipelineStageAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'pipeline', 'brokerage', 'color', 'position']
    list_filter = [BrokerageListFilter, ('pipeline', admin.RelatedOnlyFieldListFilter), 'created_at', 'updated_at']
    search_fields = ['name', 'pipeline__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Deal)
class DealAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['title', 'brokerage', 'client', 'stage', 'value', 'status', 'stage_changed_at']
    list_filter = [
        BrokerageListFilter,
        ('stage', admin.RelatedOnlyFieldListFilter),
        'status',
        'stage_changed_at',
        'created_at',
        'updated_at',
    ]
    search_fields = ['title', 'client__name', 'client__document', 'proposal__client__name', 'proposal__client__document']
    readonly_fields = ['created_at', 'updated_at', 'stage_changed_at']
