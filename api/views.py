from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied
from projets.models import Projet, MembreProjet
from taches.models import Tache
from .serializers import ProjetSerializer, TacheSerializer
from .permissions import EstMembreProjet


class ProjetListAPIView(generics.ListCreateAPIView):
    """
    Liste tous les projets dont l'utilisateur est membre.
    Permet aussi la création d'un projet (POST).
    """
    serializer_class = ProjetSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        membres = MembreProjet.objects.filter(utilisateur=user).values_list('projet_id', flat=True)
        return Projet.objects.filter(id__in=membres)


class ProjetDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    Détail, modification, suppression d'un projet.
    L'utilisateur doit être membre du projet.
    """
    serializer_class = ProjetSerializer
    permission_classes = [permissions.IsAuthenticated, EstMembreProjet]

    def get_queryset(self):
        user = self.request.user
        membres = MembreProjet.objects.filter(utilisateur=user).values_list('projet_id', flat=True)
        return Projet.objects.filter(id__in=membres)


class TacheListCreateAPIView(generics.ListCreateAPIView):
    """
    Liste et création des tâches pour un projet spécifique (projet_pk dans l'URL).
    """
    serializer_class = TacheSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        projet_pk = self.kwargs['projet_pk']
        if not MembreProjet.objects.filter(projet_id=projet_pk, utilisateur=self.request.user).exists():
            raise PermissionDenied("Vous n'êtes pas membre de ce projet.")
        return Tache.objects.filter(projet_id=projet_pk)

    def perform_create(self, serializer):
        projet_pk = self.kwargs['projet_pk']
        projet = Projet.objects.get(pk=projet_pk)
        # Le créateur est l'utilisateur connecté, le projet est celui de l'URL
        serializer.save(projet=projet, cree_par=self.request.user)


class TacheDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    Détail, modification, suppression d'une tâche.
    Vérification d'accès via EstMembreProjet.
    """
    serializer_class = TacheSerializer
    permission_classes = [permissions.IsAuthenticated, EstMembreProjet]

    def get_queryset(self):
        return Tache.objects.all()