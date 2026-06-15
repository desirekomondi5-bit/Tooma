from rest_framework import serializers
from projets.models import Projet

class ProjetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Projet
        fields = ['id', 'nom', 'description', 'couleur', 'statut', 'date_creation', 'date_limite', 'chef']
        read_only_fields = ['id', 'date_creation']
        
from taches.models import Tache

class TacheSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tache
        fields = ['id', 'titre', 'description', 'projet', 'assigne_a', 'cree_par', 'priorite', 'statut', 'date_limite', 'ordre']
        read_only_fields = ['id', 'cree_par']