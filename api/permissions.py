from rest_framework import permissions
from projets.models import MembreProjet

class EstMembreProjet(permissions.BasePermission):
    """
    Permission : l'utilisateur doit être membre du projet.
    """
    def has_object_permission(self, request, view, obj):
        # Pour un objet Projet
        if hasattr(obj, 'projet'):
            projet = obj.projet
        else:
            projet = obj
        return MembreProjet.objects.filter(projet=projet, utilisateur=request.user).exists()