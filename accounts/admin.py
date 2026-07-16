from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from accounts.models import BrokerageMembership, User
from base.admin import BrokerageListFilter, TenantAdminMixin, get_user_brokerage_ids


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Informacoes pessoais', {'fields': ('first_name', 'last_name')}),
        ('Permissoes', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions',
            ),
        }),
        ('Datas importantes', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2'),
        }),
    )
    list_display = ['email', 'first_name', 'last_name', 'brokerages_display', 'is_staff', 'is_active']
    list_filter = [
        BrokerageListFilter,
        'is_staff',
        'is_superuser',
        'is_active',
        'groups',
        'date_joined',
        'last_login',
    ]
    ordering = ['email']
    search_fields = [
        'email',
        'first_name',
        'last_name',
        'brokerage_memberships__brokerage__name',
        'brokerage_memberships__brokerage__cnpj',
    ]

    @admin.display(description='Corretoras')
    def brokerages_display(self, obj):
        brokerages = obj.brokerage_memberships.filter(is_active=True).select_related('brokerage')
        return ', '.join(membership.brokerage.name for membership in brokerages) or '-'

    def get_queryset(self, request):
        queryset = super().get_queryset(request).prefetch_related('brokerage_memberships__brokerage')
        if request.user.is_superuser:
            return queryset
        brokerage_ids = get_user_brokerage_ids(request.user)
        if not brokerage_ids:
            return queryset.none()
        return queryset.filter(
            brokerage_memberships__brokerage_id__in=brokerage_ids,
            brokerage_memberships__is_active=True,
        ).distinct()


@admin.register(BrokerageMembership)
class BrokerageMembershipAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ['user', 'brokerage', 'role', 'is_active', 'created_at']
    list_filter = [BrokerageListFilter, 'role', 'is_active', 'created_at', 'updated_at']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'brokerage__name', 'brokerage__cnpj', 'brokerage__slug']
    autocomplete_fields = ['user', 'brokerage']
    readonly_fields = ['created_at', 'updated_at']
