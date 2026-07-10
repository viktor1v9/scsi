from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views import View

from notifications.models import Notification


class NotificationQuerysetMixin(LoginRequiredMixin):
    def get_queryset(self):
        return Notification.objects.for_brokerage(self.request.current_brokerage).filter(user=self.request.user)


class NotificationListView(NotificationQuerysetMixin, View):
    def get(self, request):
        queryset = self.get_queryset().exclude(status=Notification.Status.ARCHIVED)
        unread_count = queryset.filter(status=Notification.Status.UNREAD).count()
        notifications = [
            {
                'id': notification.pk,
                'title': notification.title,
                'message': notification.message,
                'level': notification.level,
                'status': notification.status,
                'created_at': notification.created_at.strftime('%d/%m/%Y %H:%M'),
                'open_url': request.build_absolute_uri(notification.get_open_url()),
            }
            for notification in queryset[:8]
        ]
        return JsonResponse({'unread_count': unread_count, 'notifications': notifications})


class NotificationMarkReadView(NotificationQuerysetMixin, View):
    def post(self, request, pk):
        notification = get_object_or_404(self.get_queryset(), pk=pk)
        notification.mark_as_read()
        return JsonResponse({'status': 'ok'})


class NotificationOpenView(NotificationQuerysetMixin, View):
    def get(self, request, pk):
        notification = get_object_or_404(self.get_queryset(), pk=pk)
        notification.mark_as_read()
        if notification.link_url:
            return redirect(notification.link_url)
        return redirect('dashboard')
