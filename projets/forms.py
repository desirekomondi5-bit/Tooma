from django import forms
from .models import Projet

class ProjetForm(forms.ModelForm):

    class Meta:
        model = Projet
        fields = ['nom', 'description', 'couleur', 'date_limite']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du projet'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Description du projet'
            }),
            'couleur': forms.TextInput(attrs={
                'class': 'form-control form-control-color',
                'type': 'color'
            }),
            'date_limite': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }