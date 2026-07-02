from django import forms

from insurance_lines.models import Coverage, InsuranceLine


class InsuranceLineForm(forms.ModelForm):
    class Meta:
        model = InsuranceLine
        fields = ['name', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CoverageForm(forms.ModelForm):
    class Meta:
        model = Coverage
        fields = ['insurance_line', 'name', 'description']
        widgets = {
            'insurance_line': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def __init__(self, *args, brokerage=None, **kwargs):
        super().__init__(*args, **kwargs)
        if brokerage is not None:
            self.fields['insurance_line'].queryset = InsuranceLine.objects.for_brokerage(brokerage)

    def clean_insurance_line(self):
        insurance_line = self.cleaned_data['insurance_line']
        if self.instance.brokerage_id and insurance_line.brokerage_id != self.instance.brokerage_id:
            raise forms.ValidationError('Ramo de seguro nao pertence a corretora atual.')
        return insurance_line
