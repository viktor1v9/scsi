from django import forms

from insurers.models import Insurer


class InsurerForm(forms.ModelForm):
    class Meta:
        model = Insurer
        fields = ['name', 'cnpj', 'contact_email', 'phone']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'cnpj': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }
