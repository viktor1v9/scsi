from django.contrib import admin

from attachments.models import Attachment


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ['original_name', 'brokerage', 'content_type', 'object_id', 'mime_type', 'size', 'uploaded_by', 'created_at']
    list_filter = ['brokerage', 'content_type', 'mime_type']
    search_fields = ['original_name', 'mime_type', 'uploaded_by__email']
    readonly_fields = ['id', 'created_at', 'updated_at']

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)
