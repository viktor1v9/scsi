from decimal import Decimal

from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory

from commissions.models import Agent, Commission, CommissionSplit, Producer
from policies.models import Policy
from proposals.models import Proposal


class AgentForm(forms.ModelForm):
    class Meta:
        model = Agent
        fields = ['name', 'type', 'document', 'default_commission_rate']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'type': forms.Select(attrs={'class': 'form-select'}),
            'document': forms.TextInput(attrs={'class': 'form-control'}),
            'default_commission_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class ProducerForm(forms.ModelForm):
    class Meta:
        model = Producer
        fields = ['agent', 'name', 'document', 'default_commission_rate']
        widgets = {
            'agent': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'document': forms.TextInput(attrs={'class': 'form-control'}),
            'default_commission_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

    def __init__(self, *args, brokerage=None, **kwargs):
        super().__init__(*args, **kwargs)
        if brokerage is not None:
            self.instance.brokerage = brokerage
            self.fields['agent'].queryset = Agent.objects.for_brokerage(brokerage)


class CommissionForm(forms.ModelForm):
    class Meta:
        model = Commission
        fields = ['proposal', 'policy', 'premium_amount', 'commission_rate', 'status']
        widgets = {
            'proposal': forms.Select(attrs={'class': 'form-select'}),
            'policy': forms.Select(attrs={'class': 'form-select'}),
            'premium_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'commission_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, brokerage=None, **kwargs):
        super().__init__(*args, **kwargs)
        if brokerage is not None:
            self.instance.brokerage = brokerage
            self.fields['proposal'].queryset = Proposal.objects.for_brokerage(brokerage)
            self.fields['policy'].queryset = Policy.objects.for_brokerage(brokerage)


class CommissionSplitForm(forms.ModelForm):
    class Meta:
        model = CommissionSplit
        fields = ['recipient_type', 'agent', 'producer', 'rate', 'amount']
        widgets = {
            'recipient_type': forms.Select(attrs={'class': 'form-select'}),
            'agent': forms.Select(attrs={'class': 'form-select'}),
            'producer': forms.Select(attrs={'class': 'form-select'}),
            'rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class BaseCommissionSplitFormSet(BaseInlineFormSet):
    def __init__(self, *args, brokerage=None, gross_amount=Decimal('0'), **kwargs):
        self.brokerage = brokerage
        self.gross_amount = gross_amount
        super().__init__(*args, **kwargs)
        for form in self.forms:
            form.instance.brokerage = brokerage
            form.fields['agent'].queryset = Agent.objects.for_brokerage(brokerage)
            form.fields['producer'].queryset = Producer.objects.for_brokerage(brokerage)

    def clean(self):
        super().clean()
        total = Decimal('0')
        for form in self.forms:
            if not hasattr(form, 'cleaned_data') or form.cleaned_data.get('DELETE'):
                continue
            if not form.cleaned_data:
                continue
            rate = form.cleaned_data.get('rate') or Decimal('0')
            amount = form.cleaned_data.get('amount') or Decimal('0')
            if rate and not amount:
                amount = (self.gross_amount * rate / Decimal('100')).quantize(Decimal('0.01'))
                form.cleaned_data['amount'] = amount
            total += amount
        if total > self.gross_amount:
            raise forms.ValidationError('A soma dos repasses nao pode exceder a comissao bruta.')


CommissionSplitFormSet = inlineformset_factory(
    Commission,
    CommissionSplit,
    form=CommissionSplitForm,
    formset=BaseCommissionSplitFormSet,
    extra=2,
    can_delete=True,
)
