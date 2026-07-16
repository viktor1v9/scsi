from django.contrib import admin

from attachments.models import Attachment
from base.admin import BrokerageListFilter, TenantAdminMixin


@admin.register(Attachment)
class AttachmentAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['original_name', 'brokerage', 'content_type', 'object_id', 'mime_type', 'size', 'uploaded_by', 'created_at']
    list_filter = [BrokerageListFilter, 'content_type', 'mime_type', 'created_at', 'updated_at']
    search_fields = ['original_name', 'mime_type', 'uploaded_by__email', 'brokerage__name', 'brokerage__cnpj']
    readonly_fields = ['id', 'created_at', 'updated_at']
