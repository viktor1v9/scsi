from django import forms

from policies.models import Endorsement, Policy, Renewal
from proposals.models import Proposal


class EndorsementForm(forms.ModelForm):
    class Meta:
        model = Endorsement
        fields = ['policy', 'type', 'status', 'effective_date', 'description']
        widgets = {
            'policy': forms.Select(attrs={'class': 'form-select'}),
            'type': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'effective_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def __init__(self, *args, brokerage=None, **kwargs):
        super().__init__(*args, **kwargs)
        if brokerage is not None:
            self.instance.brokerage = brokerage
            self.fields['policy'].queryset = Policy.objects.for_brokerage(brokerage)

    def clean_policy(self):
        policy = self.cleaned_data['policy']
        brokerage = self.instance.brokerage
        if brokerage and policy.brokerage_id != brokerage.id:
            raise forms.ValidationError('Apolice nao pertence a corretora atual.')
        return policy


class RenewalForm(forms.ModelForm):
    class Meta:
        model = Renewal
        fields = ['policy', 'status', 'due_date', 'new_proposal', 'notes']
        widgets = {
            'policy': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'new_proposal': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, brokerage=None, **kwargs):
        super().__init__(*args, **kwargs)
        if brokerage is not None:
            self.instance.brokerage = brokerage
            self.fields['policy'].queryset = Policy.objects.for_brokerage(brokerage)
            self.fields['new_proposal'].queryset = Proposal.objects.for_brokerage(brokerage)

    def clean(self):
        cleaned_data = super().clean()
        brokerage = self.instance.brokerage
        policy = cleaned_data.get('policy')
        new_proposal = cleaned_data.get('new_proposal')
        if brokerage and policy and policy.brokerage_id != brokerage.id:
            self.add_error('policy', 'Apolice nao pertence a corretora atual.')
        if brokerage and new_proposal and new_proposal.brokerage_id != brokerage.id:
            self.add_error('new_proposal', 'Nova proposta nao pertence a corretora atual.')
        return cleaned_data
