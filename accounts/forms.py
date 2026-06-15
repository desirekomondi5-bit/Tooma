from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser
from django import forms


class InscriptionForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = [
            'username',
            'email',
            'password1',
            'password2'
        ]
        
class CustomUserChangeForm(forms.ModelForm):
    """Formulaire pour modifier les infos du profil (sans le mot de passe)."""
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'bio', 'photo_profil']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
            'photo_profil': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ajoute des classes Bootstrap pour chaque champ
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})