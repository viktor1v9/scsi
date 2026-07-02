from django.contrib.auth.mixins import LoginRequiredMixin


class TenantQuerysetMixin(LoginRequiredMixin):
    tenant_field = 'brokerage'

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(**{self.tenant_field: self.request.current_brokerage})


class TenantFormMixin(TenantQuerysetMixin):
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.instance.brokerage = self.request.current_brokerage
        return form

    def form_valid(self, form):
        form.instance.brokerage = self.request.current_brokerage
        return super().form_valid(form)
