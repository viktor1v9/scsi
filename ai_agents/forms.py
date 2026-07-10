from django import forms

from ai_agents.models import AIAgentSession


class ChatMessageForm(forms.Form):
    message = forms.CharField(
        label='Mensagem',
        widget=forms.Textarea(
            attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Pergunte sobre clientes, apolices, sinistros, propostas, comissoes ou CRM...',
            }
        ),
    )


class AIAgentSessionForm(forms.ModelForm):
    class Meta:
        model = AIAgentSession
        fields = ['title']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome da conversa'}),
        }
