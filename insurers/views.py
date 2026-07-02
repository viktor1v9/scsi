from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from base.views import TenantFormMixin, TenantQuerysetMixin
from insurers.forms import InsurerForm
from insurers.models import Insurer


class InsurerListView(TenantQuerysetMixin, ListView):
    model = Insurer
    context_object_name = 'insurers'
    paginate_by = 20


class InsurerDetailView(TenantQuerysetMixin, DetailView):
    model = Insurer


class InsurerCreateView(TenantFormMixin, CreateView):
    model = Insurer
    form_class = InsurerForm
    success_url = reverse_lazy('insurer_list')


class InsurerUpdateView(TenantFormMixin, UpdateView):
    model = Insurer
    form_class = InsurerForm
    success_url = reverse_lazy('insurer_list')


class InsurerDeleteView(TenantQuerysetMixin, DeleteView):
    model = Insurer
    success_url = reverse_lazy('insurer_list')
