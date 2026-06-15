from django import forms
from .models import Tache
from projets.models import MembreProjet

class TacheForm(forms.ModelForm):
    class Meta:
        model = Tache
        fields = ['titre', 'description', 'priorite', 'date_limite', 'assigne_a']
        widgets = {
            'date_limite': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        # Récupère le projet passé en paramètre, s'il existe
        projet = kwargs.pop('projet', None)
        super().__init__(*args, **kwargs)
        
        if projet:
            # Filtre les membres de ce projet uniquement
            membres_ids = MembreProjet.objects.filter(projet=projet).values_list('utilisateur_id', flat=True)
            self.fields['assigne_a'].queryset = self.fields['assigne_a'].queryset.filter(id__in=membres_ids)
            self.fields['assigne_a'].empty_label = "Non assigné"
        else:
            # Si aucun projet n'est fourni (cas improbable), on ne montre personne
            self.fields['assigne_a'].queryset = self.fields['assigne_a'].queryset.none()