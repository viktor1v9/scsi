import os

from celery import Celery
from kombu import Exchange, Queue

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

app = Celery('scsi')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.conf.task_queues = (
    Queue('default', Exchange('default'), routing_key='default'),
    Queue('ai', Exchange('ai'), routing_key='ai'),
    Queue('reports', Exchange('reports'), routing_key='reports'),
)
app.conf.task_default_queue = 'default'
app.conf.task_default_exchange = 'default'
app.conf.task_default_routing_key = 'default'
app.autodiscover_tasks()
