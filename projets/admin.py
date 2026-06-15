from django.contrib import admin
from .models import Projet, MembreProjet

@admin.register(Projet)
class ProjetAdmin(admin.ModelAdmin):
    list_display = ['nom', 'chef','statut', 'date_creation', 'date_limite']
    list_filter = ['statut']
    search_fields = ['nom', 'chef__username']
    
admin.site.register(MembreProjet)
class MembreProjetAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'projet', 'role','date_ajout']
    list_filter = ['role']
    search_fields = ['utilisateur__username', 'projet__nom']
    

# Register your models here.
