from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from attachments.services import build_attachment_context
from base.views import TenantQuerysetMixin
from clients.models import Client
from insurance_lines.models import InsuranceLine
from insurers.models import Insurer
from proposals.forms import ProposalCoveredItemFormSet, ProposalForm
from proposals.models import Proposal


class ProposalListView(TenantQuerysetMixin, ListView):
    model = Proposal
    context_object_name = 'proposals'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().select_related('client', 'insurer', 'insurance_line')
        status = self.request.GET.get('status')
        client = self.request.GET.get('client')
        insurer = self.request.GET.get('insurer')
        insurance_line = self.request.GET.get('insurance_line')
        query = self.request.GET.get('q')

        if status:
            queryset = queryset.filter(status=status)
        if client:
            queryset = queryset.filter(client_id=client)
        if insurer:
            queryset = queryset.filter(insurer_id=insurer)
        if insurance_line:
            queryset = queryset.filter(insurance_line_id=insurance_line)
        if query:
            queryset = queryset.filter(
                Q(client__name__icontains=query)
                | Q(insurer__name__icontains=query)
                | Q(insurance_line__name__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        brokerage = self.request.current_brokerage
        context['statuses'] = Proposal.Status.choices
        context['clients'] = Client.objects.for_brokerage(brokerage)
        context['insurers'] = Insurer.objects.for_brokerage(brokerage)
        context['insurance_lines'] = InsuranceLine.objects.for_brokerage(brokerage)
        context['filters'] = self.request.GET
        return context


class ProposalDetailView(TenantQuerysetMixin, DetailView):
    model = Proposal

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related('client', 'insurer', 'insurance_line')
            .prefetch_related('covered_items')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_generate_policy'] = (
            self.object.status == Proposal.Status.APPROVED
            and not hasattr(self.object, 'policy')
        )
        context.update(build_attachment_context(request=self.request, obj=self.object, entity_type='proposal'))
        return context


class ProposalFormsetMixin(TenantQuerysetMixin):
    model = Proposal
    form_class = ProposalForm
    success_url = reverse_lazy('proposal_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['brokerage'] = self.request.current_brokerage
        return kwargs

    def get_formset(self):
        kwargs = {'prefix': 'items'}
        if self.request.method in ('POST', 'PUT'):
            kwargs['data'] = self.request.POST
        if self.object is not None:
            kwargs['instance'] = self.object
        return ProposalCoveredItemFormSet(**kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if 'formset' not in context:
            context['formset'] = self.get_formset()
        return context

    def form_valid(self, form):
        formset = self.get_formset()
        if not formset.is_valid():
            return self.form_invalid(form)

        with transaction.atomic():
            proposal = form.save(commit=False)
            proposal.brokerage = self.request.current_brokerage
            proposal.full_clean()
            proposal.save()
            form.save_m2m()

            formset.instance = proposal
            items = formset.save(commit=False)
            for deleted_item in formset.deleted_objects:
                deleted_item.delete()
            for item in items:
                item.brokerage = self.request.current_brokerage
                item.proposal = proposal
                item.full_clean()
                item.save()
            formset.save_m2m()

        self.object = proposal
        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form=form, formset=self.get_formset()))


class ProposalCreateView(ProposalFormsetMixin, CreateView):
    pass


class ProposalUpdateView(ProposalFormsetMixin, UpdateView):
    pass
