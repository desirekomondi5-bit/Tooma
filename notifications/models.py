from django.db import models
from django.conf import settings

class Notification(models.Model):

    TYPE_ASSIGNATION = 'assignation'
    TYPE_COMMENTAIRE = 'commentaire'
    TYPE_STATUT = 'statut'

    TYPE_CHOICES = [
        (TYPE_ASSIGNATION, 'Assignation'),
        (TYPE_COMMENTAIRE, 'Commentaire'),
        (TYPE_STATUT, 'Changement de statut'),
    ]

    destinataire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    message = models.TextField()
    type_notification = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default=TYPE_ASSIGNATION
    )
    lu = models.BooleanField(default=False)
    lien = models.CharField(max_length=200, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return f"Notification pour {self.destinataire.username}"