from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from attachments.services import build_attachment_context
from base.views import TenantFormMixin, TenantQuerysetMixin
from policies.forms import EndorsementForm, RenewalForm
from policies.models import Endorsement, Policy, Renewal
from policies.services import generate_policy_from_proposal
from proposals.models import Proposal


class PolicyListView(TenantQuerysetMixin, ListView):
    model = Policy
    context_object_name = 'policies'
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().select_related('client', 'insurer', 'insurance_line', 'proposal')


class PolicyDetailView(TenantQuerysetMixin, DetailView):
    model = Policy

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related('client', 'insurer', 'insurance_line', 'proposal')
            .prefetch_related('covered_items')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(build_attachment_context(request=self.request, obj=self.object, entity_type='policy'))
        return context


class GeneratePolicyFromProposalView(TenantQuerysetMixin, View):
    def post(self, request, pk):
        proposal = get_object_or_404(
            Proposal.objects.for_brokerage(request.current_brokerage),
            pk=pk,
        )
        try:
            policy = generate_policy_from_proposal(
                brokerage=request.current_brokerage,
                proposal=proposal,
                user=request.user,
            )
        except PermissionDenied:
            raise
        except ValidationError as error:
            messages.error(request, '; '.join(error.messages))
            return redirect('proposal_detail', pk=proposal.pk)

        messages.success(request, 'Apolice gerada com sucesso.')
        return redirect('policy_detail', pk=policy.pk)


class EndorsementListView(TenantQuerysetMixin, ListView):
    model = Endorsement
    context_object_name = 'endorsements'
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().select_related('policy')


class EndorsementDetailView(TenantQuerysetMixin, DetailView):
    model = Endorsement

    def get_queryset(self):
        return super().get_queryset().select_related('policy')


class EndorsementFormMixin(TenantFormMixin):
    model = Endorsement
    form_class = EndorsementForm
    success_url = reverse_lazy('endorsement_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['brokerage'] = self.request.current_brokerage
        return kwargs


class EndorsementCreateView(EndorsementFormMixin, CreateView):
    pass


class EndorsementUpdateView(EndorsementFormMixin, UpdateView):
    pass


class EndorsementDeleteView(TenantQuerysetMixin, DeleteView):
    model = Endorsement
    success_url = reverse_lazy('endorsement_list')


class RenewalListView(TenantQuerysetMixin, ListView):
    model = Renewal
    context_object_name = 'renewals'
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().select_related('policy', 'new_proposal')


class RenewalFormMixin(TenantFormMixin):
    model = Renewal
    form_class = RenewalForm
    success_url = reverse_lazy('renewal_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['brokerage'] = self.request.current_brokerage
        return kwargs


class RenewalCreateView(RenewalFormMixin, CreateView):
    pass


class RenewalUpdateView(RenewalFormMixin, UpdateView):
    pass
