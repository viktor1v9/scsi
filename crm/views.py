from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from base.views import TenantFormMixin, TenantQuerysetMixin
from clients.models import Client
from crm.forms import DealForm, PipelineForm, PipelineStageForm
from crm.models import Deal, Pipeline, PipelineStage
from crm.services import get_default_pipeline


class PipelineListView(TenantQuerysetMixin, ListView):
    model = Pipeline
    context_object_name = 'pipelines'


class PipelineFormMixin(TenantFormMixin):
    model = Pipeline
    form_class = PipelineForm
    success_url = reverse_lazy('pipeline_list')


class PipelineCreateView(PipelineFormMixin, CreateView):
    pass


class PipelineUpdateView(PipelineFormMixin, UpdateView):
    pass


class PipelineDeleteView(TenantQuerysetMixin, DeleteView):
    model = Pipeline
    success_url = reverse_lazy('pipeline_list')


class PipelineStageListView(TenantQuerysetMixin, ListView):
    model = PipelineStage
    context_object_name = 'stages'

    def get_queryset(self):
        return super().get_queryset().select_related('pipeline')


class PipelineStageFormMixin(TenantFormMixin):
    model = PipelineStage
    form_class = PipelineStageForm
    success_url = reverse_lazy('pipeline_stage_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['brokerage'] = self.request.current_brokerage
        return kwargs


class PipelineStageCreateView(PipelineStageFormMixin, CreateView):
    pass


class PipelineStageUpdateView(PipelineStageFormMixin, UpdateView):
    pass


class PipelineStageDeleteView(TenantQuerysetMixin, DeleteView):
    model = PipelineStage
    success_url = reverse_lazy('pipeline_stage_list')


class DealListView(TenantQuerysetMixin, ListView):
    model = Deal
    context_object_name = 'deals'
    paginate_by = 20
    template_name = 'crm/deal_list.html'

    def get_queryset(self):
        queryset = super().get_queryset().select_related('client', 'proposal', 'stage', 'stage__pipeline')
        query = self.request.GET.get('q')
        status = self.request.GET.get('status')
        stage = self.request.GET.get('stage')
        client = self.request.GET.get('client')
        ordering = self.request.GET.get('ordering')

        if query:
            queryset = queryset.filter(Q(title__icontains=query) | Q(client__name__icontains=query))
        if status:
            queryset = queryset.filter(status=status)
        if stage:
            queryset = queryset.filter(stage_id=stage)
        if client:
            queryset = queryset.filter(client_id=client)
        if ordering in ['created_at', '-created_at', 'value', '-value', 'status', '-status']:
            queryset = queryset.order_by(ordering)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        brokerage = self.request.current_brokerage
        context['statuses'] = Deal.Status.choices
        context['stages'] = PipelineStage.objects.for_brokerage(brokerage).select_related('pipeline')
        context['clients'] = Client.objects.for_brokerage(brokerage)
        context['filters'] = self.request.GET
        return context


class DealDetailView(TenantQuerysetMixin, DetailView):
    model = Deal

    def get_queryset(self):
        return super().get_queryset().select_related('client', 'proposal', 'stage', 'stage__pipeline')


class DealFormMixin(TenantFormMixin):
    model = Deal
    form_class = DealForm
    success_url = reverse_lazy('deal_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['brokerage'] = self.request.current_brokerage
        return kwargs


class DealCreateView(DealFormMixin, CreateView):
    pass


class DealUpdateView(DealFormMixin, UpdateView):
    pass


class DealDeleteView(TenantQuerysetMixin, DeleteView):
    model = Deal
    success_url = reverse_lazy('deal_list')


class DealKanbanView(TenantQuerysetMixin, TemplateView):
    template_name = 'crm/deal_kanban.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        brokerage = self.request.current_brokerage
        pipeline = get_default_pipeline(brokerage=brokerage)
        stages = list(PipelineStage.objects.for_brokerage(brokerage).filter(pipeline=pipeline).order_by('position'))
        columns = []
        for stage in stages:
            deals = (
                Deal.objects.for_brokerage(brokerage)
                .filter(stage=stage)
                .select_related('client', 'proposal')
                .order_by('-updated_at')
            )
            columns.append({'stage': stage, 'deals': deals})
        context['pipeline'] = pipeline
        context['columns'] = columns
        return context


class DealMoveView(TenantQuerysetMixin, View):
    def post(self, request, pk):
        deal = get_object_or_404(Deal.objects.for_brokerage(request.current_brokerage), pk=pk)
        stage = get_object_or_404(PipelineStage.objects.for_brokerage(request.current_brokerage), pk=request.POST.get('stage_id'))
        deal.stage = stage
        deal.stage_changed_at = timezone.now()
        deal.full_clean()
        deal.save(update_fields=['stage', 'stage_changed_at', 'updated_at'])
        return JsonResponse({'ok': True, 'stage_id': stage.pk})
