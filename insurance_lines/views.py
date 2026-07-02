from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from base.views import TenantFormMixin, TenantQuerysetMixin
from insurance_lines.forms import CoverageForm, InsuranceLineForm
from insurance_lines.models import Coverage, InsuranceLine


class InsuranceLineListView(TenantQuerysetMixin, ListView):
    model = InsuranceLine
    context_object_name = 'insurance_lines'
    paginate_by = 20


class InsuranceLineDetailView(TenantQuerysetMixin, DetailView):
    model = InsuranceLine


class InsuranceLineCreateView(TenantFormMixin, CreateView):
    model = InsuranceLine
    form_class = InsuranceLineForm
    success_url = reverse_lazy('insurance_line_list')


class InsuranceLineUpdateView(TenantFormMixin, UpdateView):
    model = InsuranceLine
    form_class = InsuranceLineForm
    success_url = reverse_lazy('insurance_line_list')


class InsuranceLineDeleteView(TenantQuerysetMixin, DeleteView):
    model = InsuranceLine
    success_url = reverse_lazy('insurance_line_list')


class CoverageListView(TenantQuerysetMixin, ListView):
    model = Coverage
    context_object_name = 'coverages'
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().select_related('insurance_line')


class CoverageDetailView(TenantQuerysetMixin, DetailView):
    model = Coverage

    def get_queryset(self):
        return super().get_queryset().select_related('insurance_line')


class CoverageFormMixin(TenantFormMixin):
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['brokerage'] = self.request.current_brokerage
        return kwargs


class CoverageCreateView(CoverageFormMixin, CreateView):
    model = Coverage
    form_class = CoverageForm
    success_url = reverse_lazy('coverage_list')


class CoverageUpdateView(CoverageFormMixin, UpdateView):
    model = Coverage
    form_class = CoverageForm
    success_url = reverse_lazy('coverage_list')


class CoverageDeleteView(TenantQuerysetMixin, DeleteView):
    model = Coverage
    success_url = reverse_lazy('coverage_list')
