from django import forms
from django.forms import inlineformset_factory

from clients.models import Client
from insurance_lines.models import InsuranceLine
from insurers.models import Insurer
from proposals.models import Proposal, ProposalCoveredItem


class ProposalForm(forms.ModelForm):
    class Meta:
        model = Proposal
        fields = [
            'client',
            'insurer',
            'insurance_line',
            'status',
            'premium_amount',
            'commission_amount',
            'proposed_start_date',
            'proposed_end_date',
            'observations',
        ]
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'insurer': forms.Select(attrs={'class': 'form-select'}),
            'insurance_line': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'premium_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'commission_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'proposed_start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'proposed_end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'observations': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def __init__(self, *args, brokerage=None, **kwargs):
        super().__init__(*args, **kwargs)
        if brokerage is not None:
            self.instance.brokerage = brokerage
            self.fields['client'].queryset = Client.objects.for_brokerage(brokerage)
            self.fields['insurer'].queryset = Insurer.objects.for_brokerage(brokerage)
            self.fields['insurance_line'].queryset = InsuranceLine.objects.for_brokerage(brokerage)

    def clean(self):
        cleaned_data = super().clean()
        brokerage = self.instance.brokerage
        for field_name in ['client', 'insurer', 'insurance_line']:
            related = cleaned_data.get(field_name)
            if brokerage and related and related.brokerage_id != brokerage.id:
                self.add_error(field_name, 'Registro nao pertence a corretora atual.')
        return cleaned_data


class ProposalCoveredItemForm(forms.ModelForm):
    class Meta:
        model = ProposalCoveredItem
        fields = ['item_type', 'description']
        widgets = {
            'item_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


ProposalCoveredItemFormSet = inlineformset_factory(
    Proposal,
    ProposalCoveredItem,
    form=ProposalCoveredItemForm,
    extra=3,
    can_delete=True,
)
