from django.contrib import admin
from .models import Tache, Commentaire

@admin.register(Tache)
class TacheAdmin(admin.ModelAdmin):
    list_display = ['titre', 'projet', 'assigne_a', 'priorite', 'statut', 'date_limite']
    list_filter = ['statut', 'priorite']
    search_fields = ['titre', 'projet__nom', 'assigne_a__username']

@admin.register(Commentaire)
class CommentaireAdmin(admin.ModelAdmin):
    list_display = ['auteur', 'tache', 'date_creation']
    search_fields = ['auteur__username', 'tache__titre']
    
    