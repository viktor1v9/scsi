from django import forms

from reports.models import ReportExport


class ReportExportForm(forms.Form):
    report_type = forms.ChoiceField(
        choices=ReportExport.ReportType.choices,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    format = forms.ChoiceField(
        choices=ReportExport.Format.choices,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    status = forms.CharField(
        required=False,
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex.: active, sent, paid'}),
    )

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        if start_date and end_date and start_date > end_date:
            raise forms.ValidationError('Periodo inicial nao pode ser maior que o periodo final.')
        return cleaned_data

    def filters_payload(self):
        return {
            'start_date': self.cleaned_data['start_date'].isoformat() if self.cleaned_data.get('start_date') else '',
            'end_date': self.cleaned_data['end_date'].isoformat() if self.cleaned_data.get('end_date') else '',
            'status': self.cleaned_data.get('status', '').strip(),
        }
