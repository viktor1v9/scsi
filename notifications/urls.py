from django.urls import path

from notifications.views import NotificationListView, NotificationMarkReadView, NotificationOpenView


urlpatterns = [
    path('api/', NotificationListView.as_view(), name='notification_api'),
    path('<int:pk>/abrir/', NotificationOpenView.as_view(), name='notification_open'),
    path('<int:pk>/ler/', NotificationMarkReadView.as_view(), name='notification_mark_read'),
]
