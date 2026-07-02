from django import forms
from django.utils import timezone

from claims.models import Claim
from policies.models import Policy, PolicyCoveredItem


class ClaimForm(forms.ModelForm):
    class Meta:
        model = Claim
        fields = [
            'policy',
            'covered_item',
            'claim_number',
            'status',
            'opened_at',
            'event_date',
            'description',
            'estimated_amount',
            'indemnified_amount',
        ]
        widgets = {
            'policy': forms.Select(attrs={'class': 'form-select'}),
            'covered_item': forms.Select(attrs={'class': 'form-select'}),
            'claim_number': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'opened_at': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'estimated_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'indemnified_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

    def __init__(self, *args, brokerage=None, **kwargs):
        super().__init__(*args, **kwargs)
        if brokerage is not None:
            self.instance.brokerage = brokerage
            self.fields['policy'].queryset = Policy.objects.for_brokerage(brokerage)
            self.fields['covered_item'].queryset = PolicyCoveredItem.objects.for_brokerage(brokerage).select_related('policy')
        if self.instance.pk is None:
            self.initial.setdefault('opened_at', timezone.now().strftime('%Y-%m-%dT%H:%M'))

    def clean(self):
        cleaned_data = super().clean()
        brokerage = self.instance.brokerage
        policy = cleaned_data.get('policy')
        covered_item = cleaned_data.get('covered_item')

        if brokerage and policy and policy.brokerage_id != brokerage.id:
            self.add_error('policy', 'Apolice nao pertence a corretora atual.')
        if brokerage and covered_item and covered_item.brokerage_id != brokerage.id:
            self.add_error('covered_item', 'Item coberto nao pertence a corretora atual.')
        if policy and covered_item and covered_item.policy_id != policy.id:
            self.add_error('covered_item', 'Item coberto nao pertence a apolice informada.')
        return cleaned_data
