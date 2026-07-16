from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied

from brokerages.models import Brokerage


def get_user_brokerages(user):
    if user.is_superuser:
        return Brokerage.objects.all()
    return Brokerage.objects.filter(memberships__user=user, memberships__is_active=True).distinct()


def get_user_brokerage_ids(user):
    return list(get_user_brokerages(user).values_list('id', flat=True))


def model_has_field(model, field_name):
    return any(field.name == field_name for field in model._meta.fields)


class TenantAdminMixin:
    tenant_field = 'brokerage'
    lock_tenant_on_change = True

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset

        brokerage_ids = get_user_brokerage_ids(request.user)
        if not brokerage_ids:
            return queryset.none()
        return queryset.filter(**{f'{self.tenant_field}_id__in': brokerage_ids})

    def get_changeform_initial_data(self, request):
        initial = super().get_changeform_initial_data(request)
        if request.user.is_superuser or self.tenant_field in initial:
            return initial

        brokerage_ids = get_user_brokerage_ids(request.user)
        if len(brokerage_ids) == 1:
            initial[self.tenant_field] = brokerage_ids[0]
        return initial

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))
        if (
            self.lock_tenant_on_change
            and obj is not None
            and not request.user.is_superuser
            and self.tenant_field not in readonly_fields
        ):
            readonly_fields.append(self.tenant_field)
        return readonly_fields

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if not request.user.is_superuser:
            brokerage_ids = get_user_brokerage_ids(request.user)
            related_model = db_field.remote_field.model
            if related_model is Brokerage:
                kwargs['queryset'] = related_model.objects.filter(id__in=brokerage_ids)
            elif related_model is get_user_model():
                kwargs['queryset'] = related_model.objects.filter(
                    brokerage_memberships__brokerage_id__in=brokerage_ids,
                    brokerage_memberships__is_active=True,
                ).distinct()
            elif model_has_field(related_model, self.tenant_field):
                kwargs['queryset'] = related_model._default_manager.filter(
                    **{f'{self.tenant_field}_id__in': brokerage_ids}
                )
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser and model_has_field(obj.__class__, self.tenant_field):
            brokerage_ids = get_user_brokerage_ids(request.user)
            brokerage_id = getattr(obj, f'{self.tenant_field}_id')
            if not brokerage_id and len(brokerage_ids) == 1:
                setattr(obj, f'{self.tenant_field}_id', brokerage_ids[0])
                brokerage_id = brokerage_ids[0]
            if brokerage_id not in brokerage_ids:
                raise PermissionDenied('Objeto fora das corretoras permitidas para este usuario.')
        super().save_model(request, obj, form, change)


class TenantInlineMixin(TenantAdminMixin):
    lock_tenant_on_change = False


class BrokerageListFilter(admin.SimpleListFilter):
    title = 'corretora'
    parameter_name = 'brokerage'

    def lookups(self, request, model_admin):
        return [(brokerage.id, brokerage.name) for brokerage in get_user_brokerages(request.user)]

    def queryset(self, request, queryset):
        brokerage_id = self.value()
        if not brokerage_id:
            return queryset

        model = queryset.model
        if model is Brokerage:
            return queryset.filter(id=brokerage_id)
        if model is get_user_model():
            return queryset.filter(
                brokerage_memberships__brokerage_id=brokerage_id,
                brokerage_memberships__is_active=True,
            ).distinct()
        if model_has_field(model, 'brokerage'):
            return queryset.filter(brokerage_id=brokerage_id)
        return queryset
