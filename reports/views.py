from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import TemplateView

from reports.forms import ReportExportForm
from reports.models import ReportExport
from reports.services import mark_report_export_failed
from reports.tasks import generate_report_export_task


class ReportListView(LoginRequiredMixin, TemplateView):
    template_name = 'reports/report_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault('form', ReportExportForm())
        context['exports'] = ReportExport.objects.for_brokerage(self.request.current_brokerage).select_related('user')[:30]
        context['report_types'] = ReportExport.ReportType.choices
        return context

    def post(self, request):
        form = ReportExportForm(request.POST)
        if not form.is_valid():
            return self.render_to_response(self.get_context_data(form=form))

        export = ReportExport.objects.create(
            brokerage=request.current_brokerage,
            user=request.user,
            report_type=form.cleaned_data['report_type'],
            format=form.cleaned_data['format'],
            filters=form.filters_payload(),
        )
        try:
            generate_report_export_task.delay(export.pk, request.current_brokerage.pk)
            messages.success(request, 'Relatorio solicitado com sucesso. Voce sera notificado ao finalizar.')
        except Exception as exc:
            mark_report_export_failed(export, exc)
            messages.error(request, 'Nao foi possivel gerar o relatorio. Consulte o historico para detalhes.')
        return redirect('report_list')


class ReportDownloadView(LoginRequiredMixin, View):
    def get(self, request, pk):
        export = get_object_or_404(
            ReportExport.objects.for_brokerage(request.current_brokerage),
            pk=pk,
            status=ReportExport.Status.COMPLETED,
        )
        return FileResponse(
            export.file.open('rb'),
            as_attachment=True,
            filename=export.original_name,
            content_type=export.mime_type or 'application/octet-stream',
        )
