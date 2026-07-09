from celery import shared_task
from django.core.exceptions import PermissionDenied

from reports.models import ReportExport
from reports.services import generate_report_export


@shared_task(queue='reports')
def generate_report_export_task(export_id, brokerage_id):
    export = ReportExport.objects.select_related('brokerage', 'user').get(pk=export_id)
    if export.brokerage_id != brokerage_id:
        raise PermissionDenied('Relatorio nao pertence a corretora informada.')
    generate_report_export(export)
    return export.pk
