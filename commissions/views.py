from decimal import Decimal

from django.db import transaction
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from base.views import TenantFormMixin, TenantQuerysetMixin
from commissions.forms import AgentForm, CommissionForm, CommissionSplitFormSet, ProducerForm
from commissions.models import Agent, Commission, Producer


class AgentListView(TenantQuerysetMixin, ListView):
    model = Agent
    context_object_name = 'agents'


class AgentDetailView(TenantQuerysetMixin, DetailView):
    model = Agent


class AgentCreateView(TenantFormMixin, CreateView):
    model = Agent
    form_class = AgentForm
    success_url = reverse_lazy('agent_list')


class AgentUpdateView(TenantFormMixin, UpdateView):
    model = Agent
    form_class = AgentForm
    success_url = reverse_lazy('agent_list')


class AgentDeleteView(TenantQuerysetMixin, DeleteView):
    model = Agent
    success_url = reverse_lazy('agent_list')


class ProducerListView(TenantQuerysetMixin, ListView):
    model = Producer
    context_object_name = 'producers'

    def get_queryset(self):
        return super().get_queryset().select_related('agent')


class ProducerDetailView(TenantQuerysetMixin, DetailView):
    model = Producer


class ProducerFormMixin(TenantFormMixin):
    model = Producer
    form_class = ProducerForm
    success_url = reverse_lazy('producer_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['brokerage'] = self.request.current_brokerage
        return kwargs


class ProducerCreateView(ProducerFormMixin, CreateView):
    pass


class ProducerUpdateView(ProducerFormMixin, UpdateView):
    pass


class ProducerDeleteView(TenantQuerysetMixin, DeleteView):
    model = Producer
    success_url = reverse_lazy('producer_list')


class CommissionListView(TenantQuerysetMixin, ListView):
    model = Commission
    context_object_name = 'commissions'

    def get_queryset(self):
        return super().get_queryset().select_related('proposal', 'policy')


class CommissionDetailView(TenantQuerysetMixin, DetailView):
    model = Commission

    def get_queryset(self):
        return super().get_queryset().select_related('proposal', 'policy').prefetch_related('splits')


class CommissionFormsetMixin(TenantQuerysetMixin):
    model = Commission
    form_class = CommissionForm
    success_url = reverse_lazy('commission_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['brokerage'] = self.request.current_brokerage
        return kwargs

    def _gross_from_form(self, form):
        if form.is_bound and form.is_valid():
            premium = form.cleaned_data.get('premium_amount') or Decimal('0')
            rate = form.cleaned_data.get('commission_rate') or Decimal('0')
            return (premium * rate / Decimal('100')).quantize(Decimal('0.01'))
        if self.object is not None:
            return self.object.gross_amount
        return Decimal('0')

    def get_formset(self, form=None):
        kwargs = {'prefix': 'splits', 'brokerage': self.request.current_brokerage}
        if self.request.method in ('POST', 'PUT'):
            kwargs['data'] = self.request.POST
        if self.object is not None:
            kwargs['instance'] = self.object
        if form is not None:
            kwargs['gross_amount'] = self._gross_from_form(form)
        return CommissionSplitFormSet(**kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if 'formset' not in context:
            context['formset'] = self.get_formset(context.get('form'))
        return context

    def form_valid(self, form):
        formset = self.get_formset(form)
        if not formset.is_valid():
            return self.form_invalid(form)

        with transaction.atomic():
            commission = form.save(commit=False)
            commission.brokerage = self.request.current_brokerage
            commission.full_clean()
            commission.save()
            formset.instance = commission
            splits = formset.save(commit=False)
            for deleted_split in formset.deleted_objects:
                deleted_split.delete()
            for split in splits:
                split.brokerage = self.request.current_brokerage
                split.commission = commission
                if split.rate and not split.amount:
                    split.amount = (commission.gross_amount * split.rate / Decimal('100')).quantize(Decimal('0.01'))
                split.full_clean()
                split.save()
            formset.save_m2m()
            commission.recalculate_brokerage_amount()

        self.object = commission
        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form=form, formset=self.get_formset(form)))


class CommissionCreateView(CommissionFormsetMixin, CreateView):
    pass


class CommissionUpdateView(CommissionFormsetMixin, UpdateView):
    pass
