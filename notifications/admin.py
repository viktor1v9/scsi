from django.contrib import admin

from notifications.models import Notification


class TenantAdminMixin:
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        membership = request.user.brokerage_memberships.filter(is_active=True).first()
        if membership is None:
            return queryset.none()
        return queryset.filter(brokerage=membership.brokerage)


@admin.register(Notification)
class NotificationAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['title', 'brokerage', 'user', 'status', 'level', 'created_at']
    list_filter = ['brokerage', 'status', 'level']
    search_fields = ['title', 'message', 'user__email']
