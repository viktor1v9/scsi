from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from attachments.services import build_attachment_context
from base.views import TenantFormMixin, TenantQuerysetMixin
from claims.forms import ClaimForm
from claims.models import Claim


class ClaimListView(TenantQuerysetMixin, ListView):
    model = Claim
    context_object_name = 'claims'
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().select_related('policy', 'covered_item')


class ClaimDetailView(TenantQuerysetMixin, DetailView):
    model = Claim

    def get_queryset(self):
        return super().get_queryset().select_related('policy', 'covered_item')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(build_attachment_context(request=self.request, obj=self.object, entity_type='claim'))
        return context


class ClaimFormMixin(TenantFormMixin):
    model = Claim
    form_class = ClaimForm
    success_url = reverse_lazy('claim_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['brokerage'] = self.request.current_brokerage
        return kwargs


class ClaimCreateView(ClaimFormMixin, CreateView):
    pass


class ClaimUpdateView(ClaimFormMixin, UpdateView):
    pass


class ClaimDeleteView(TenantQuerysetMixin, DeleteView):
    model = Claim
    success_url = reverse_lazy('claim_list')
