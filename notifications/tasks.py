from celery import shared_task
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied

from brokerages.models import Brokerage
from notifications.models import Notification


@shared_task(queue='default')
def send_notification_task(brokerage_id, user_id, title, message, level=Notification.Level.INFO, link_url=''):
    brokerage = Brokerage.objects.get(pk=brokerage_id, is_active=True)
    user = get_user_model().objects.get(pk=user_id)
    if not user.is_superuser and not user.brokerage_memberships.filter(brokerage=brokerage, is_active=True).exists():
        raise PermissionDenied('Usuario nao pertence a corretora informada.')

    notification = Notification.objects.create(
        brokerage=brokerage,
        user=user,
        title=title,
        message=message,
        level=level,
        link_url=link_url,
    )
    return notification.pk


@shared_task(queue='default')
def create_example_notification_task(brokerage_id, user_id):
    return send_notification_task(
        brokerage_id,
        user_id,
        'Task de exemplo concluida',
        'Celery criou esta notificacao de exemplo com validacao por tenant.',
        Notification.Level.SUCCESS,
    )
