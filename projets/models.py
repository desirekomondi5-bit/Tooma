from django.db import models
from django.conf import settings

class Projet(models.Model):

    STATUT_ACTIF = 'actif'
    STATUT_ARCHIVE = 'archive'
    STATUT_TERMINE = 'termine'

    STATUT_CHOICES = [
        (STATUT_ACTIF, 'Actif'),
        (STATUT_ARCHIVE, 'Archivé'),
        (STATUT_TERMINE, 'Terminé'),
    ]

    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    couleur = models.CharField(max_length=7, default='#6C3DE0')
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default=STATUT_ACTIF
    )
    chef = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='projets_diriges'
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_limite = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return self.nom
    
class MembreProjet(models.Model):

    ROLE_CHEF = 'chef'
    ROLE_MEMBRE = 'membre'

    ROLE_CHOICES = [
        (ROLE_CHEF, 'Chef de projet'),
        (ROLE_MEMBRE, 'Membre'),
    ]

    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='memberships'
    )
    projet = models.ForeignKey(
        Projet,
        on_delete=models.CASCADE,
        related_name='membres'
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_MEMBRE
    )
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['utilisateur', 'projet']
        ordering = ['date_ajout']

    def __str__(self):
        return f"{self.utilisateur.username} — {self.projet.nom} — {self.role}"