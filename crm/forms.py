from django import forms

from clients.models import Client
from crm.models import Deal, Pipeline, PipelineStage
from proposals.models import Proposal


class PipelineForm(forms.ModelForm):
    class Meta:
        model = Pipeline
        fields = ['name', 'is_default']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class PipelineStageForm(forms.ModelForm):
    class Meta:
        model = PipelineStage
        fields = ['pipeline', 'name', 'color', 'position']
        widgets = {
            'pipeline': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'position': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, brokerage=None, **kwargs):
        super().__init__(*args, **kwargs)
        if brokerage is not None:
            self.instance.brokerage = brokerage
            self.fields['pipeline'].queryset = Pipeline.objects.for_brokerage(brokerage)


class DealForm(forms.ModelForm):
    class Meta:
        model = Deal
        fields = ['client', 'proposal', 'stage', 'title', 'value', 'status']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'proposal': forms.Select(attrs={'class': 'form-select'}),
            'stage': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, brokerage=None, **kwargs):
        super().__init__(*args, **kwargs)
        if brokerage is not None:
            self.instance.brokerage = brokerage
            self.fields['client'].queryset = Client.objects.for_brokerage(brokerage)
            self.fields['proposal'].queryset = Proposal.objects.for_brokerage(brokerage)
            self.fields['stage'].queryset = PipelineStage.objects.for_brokerage(brokerage).select_related('pipeline')

    def clean(self):
        cleaned_data = super().clean()
        brokerage = self.instance.brokerage
        for field_name in ['client', 'proposal', 'stage']:
            related = cleaned_data.get(field_name)
            if brokerage and related and related.brokerage_id != brokerage.id:
                self.add_error(field_name, 'Registro nao pertence a corretora atual.')
        return cleaned_data
