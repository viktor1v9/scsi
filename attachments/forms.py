from pathlib import Path

from django import forms


ALLOWED_EXTENSIONS = {'.pdf', '.png', '.jpg', '.jpeg', '.doc', '.docx', '.xls', '.xlsx', '.txt', '.zip'}
MAX_UPLOAD_SIZE = 10 * 1024 * 1024


class AttachmentUploadForm(forms.Form):
    file = forms.FileField(
        label='Arquivo',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'}),
    )

    def clean_file(self):
        uploaded_file = self.cleaned_data['file']
        extension = Path(uploaded_file.name).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError('Extensao de arquivo nao permitida.')
        if uploaded_file.size > MAX_UPLOAD_SIZE:
            raise forms.ValidationError('Arquivo excede o limite de 10 MB.')
        return uploaded_file
