from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from attachments.services import build_attachment_context
from base.views import TenantFormMixin, TenantQuerysetMixin
from clients.forms import ClientForm
from clients.models import Client


class ClientListView(TenantQuerysetMixin, ListView):
    model = Client
    context_object_name = 'clients'
    paginate_by = 20


class ClientDetailView(TenantQuerysetMixin, DetailView):
    model = Client

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(build_attachment_context(request=self.request, obj=self.object, entity_type='client'))
        return context


class ClientCreateView(TenantFormMixin, CreateView):
    model = Client
    form_class = ClientForm
    success_url = reverse_lazy('client_list')


class ClientUpdateView(TenantFormMixin, UpdateView):
    model = Client
    form_class = ClientForm
    success_url = reverse_lazy('client_list')


class ClientDeleteView(TenantQuerysetMixin, DeleteView):
    model = Client
    success_url = reverse_lazy('client_list')
