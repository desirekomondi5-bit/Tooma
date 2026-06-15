from django.db import models
from django.conf import settings
from projets.models import Projet

class Tache(models.Model):

    PRIORITE_FAIBLE = 'faible'
    PRIORITE_NORMALE = 'normale'
    PRIORITE_HAUTE = 'haute'
    PRIORITE_URGENTE = 'urgente'

    PRIORITE_CHOICES = [
        (PRIORITE_FAIBLE, 'Faible'),
        (PRIORITE_NORMALE, 'Normale'),
        (PRIORITE_HAUTE, 'Haute'),
        (PRIORITE_URGENTE, 'Urgente'),
    ]

    STATUT_A_FAIRE = 'a_faire'
    STATUT_EN_COURS = 'en_cours'
    STATUT_EN_REVISION = 'en_revision'
    STATUT_TERMINEE = 'terminee'

    STATUT_CHOICES = [
        (STATUT_A_FAIRE, 'À faire'),
        (STATUT_EN_COURS, 'En cours'),
        (STATUT_EN_REVISION, 'En révision'),
        (STATUT_TERMINEE, 'Terminée'),
    ]

    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    projet = models.ForeignKey(
        Projet,
        on_delete=models.CASCADE,
        related_name='taches'
    )
    assigne_a = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='taches_assignees'
    )
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='taches_creees'
    )
    priorite = models.CharField(
        max_length=20,
        choices=PRIORITE_CHOICES,
        default=PRIORITE_NORMALE
    )
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default=STATUT_A_FAIRE
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_limite = models.DateField(null=True, blank=True)
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordre', '-date_creation']

    def __str__(self):
        return self.titre
    
class Commentaire(models.Model):
    tache = models.ForeignKey(
        Tache,
        on_delete=models.CASCADE,
        related_name='commentaires'
    )
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='commentaires'
    )
    contenu = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date_creation']

    def __str__(self):
        return f"Commentaire de {self.auteur.username} sur {self.tache.titre}"