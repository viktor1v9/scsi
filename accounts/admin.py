from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from accounts.models import BrokerageMembership, User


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
    list_display = ['email', 'first_name', 'last_name', 'is_staff', 'is_active']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'groups']
    ordering = ['email']
    search_fields = ['email', 'first_name', 'last_name']


@admin.register(BrokerageMembership)
class BrokerageMembershipAdmin(admin.ModelAdmin):
    list_display = ['user', 'brokerage', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'brokerage']
    search_fields = ['user__email', 'brokerage__name', 'brokerage__slug']
    autocomplete_fields = ['user', 'brokerage']
    readonly_fields = ['created_at', 'updated_at']
