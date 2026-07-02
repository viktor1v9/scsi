from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.text import slugify

from accounts.models import BrokerageMembership, User
from brokerages.models import Brokerage


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'autocomplete': 'email',
            'placeholder': 'voce@corretora.com.br',
        }),
    )
    password = forms.CharField(
        label='Senha',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'current-password',
            'placeholder': 'Sua senha',
        }),
    )


class AccountRegistrationForm(forms.Form):
    full_name = forms.CharField(
        label='Nome do responsavel',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'autocomplete': 'name',
            'placeholder': 'Nome e sobrenome',
        }),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'autocomplete': 'email',
            'placeholder': 'voce@corretora.com.br',
        }),
    )
    password1 = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
            'placeholder': 'Crie uma senha segura',
        }),
    )
    password2 = forms.CharField(
        label='Confirmacao da senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
            'placeholder': 'Repita a senha',
        }),
    )
    brokerage_name = forms.CharField(
        label='Nome da corretora',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'SCSI Seguros',
        }),
    )
    cnpj = forms.CharField(
        label='CNPJ',
        max_length=18,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '00.000.000/0001-00',
        }),
    )
    legal_name = forms.CharField(
        label='Razao social',
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Razao social da corretora',
        }),
    )
    plan = forms.ChoiceField(
        label='Plano',
        choices=[(Brokerage.Plan.FREE, 'Free')],
        initial=Brokerage.Plan.FREE,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    def clean_email(self):
        email = User.objects.normalize_email(self.cleaned_data['email'])
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Ja existe uma conta com este email.')
        return email

    def clean_plan(self):
        plan = self.cleaned_data['plan']
        if plan != Brokerage.Plan.FREE:
            raise ValidationError('Apenas o plano free esta disponivel neste momento.')
        return plan

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'As senhas nao conferem.')

        if password1:
            try:
                validate_password(password1)
            except ValidationError as error:
                self.add_error('password1', error)

        return cleaned_data

    @transaction.atomic
    def save(self):
        full_name = self.cleaned_data['full_name'].strip()
        first_name, last_name = self._split_name(full_name)
        brokerage = Brokerage.objects.create(
            name=self.cleaned_data['brokerage_name'],
            legal_name=self.cleaned_data['legal_name'],
            cnpj=self.cleaned_data['cnpj'],
            slug=self._build_unique_slug(self.cleaned_data['brokerage_name']),
            plan=Brokerage.Plan.FREE,
            is_active=True,
        )
        from crm.services import create_default_pipeline

        create_default_pipeline(brokerage=brokerage)
        user = User.objects.create_user(
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password1'],
            first_name=first_name,
            last_name=last_name,
        )
        BrokerageMembership.objects.create(
            user=user,
            brokerage=brokerage,
            role=BrokerageMembership.Role.OWNER,
            is_active=True,
        )
        return user

    def _split_name(self, full_name):
        parts = full_name.split(maxsplit=1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ''
        return first_name, last_name

    def _build_unique_slug(self, name):
        base_slug = slugify(name) or 'corretora'
        slug = base_slug
        suffix = 2
        while Brokerage.objects.filter(slug=slug).exists():
            slug = f'{base_slug}-{suffix}'
            suffix += 1
        return slug


class StyledPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label='Email',
        max_length=254,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'autocomplete': 'email',
            'placeholder': 'voce@corretora.com.br',
        }),
    )


class StyledSetPasswordForm(SetPasswordForm):
    new_password1 = forms.CharField(
        label='Nova senha',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
            'placeholder': 'Nova senha',
        }),
    )
    new_password2 = forms.CharField(
        label='Confirmacao da nova senha',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
            'placeholder': 'Repita a nova senha',
        }),
    )
