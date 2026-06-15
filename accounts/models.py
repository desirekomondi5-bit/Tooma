from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ADMIN = 'admin'
    CHEF_PROJET = 'chef_projet'
    MEMBRE = 'membre'

    ROLE_CHOICES = [
        (ADMIN, 'Administrateur'),
        (CHEF_PROJET, 'Chef de projet'),
        (MEMBRE, 'Membre'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=MEMBRE
    )
    photo_profil = models.ImageField(
        upload_to='photos_profil/',
        blank=True,
        null=True
    )
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.username} — {self.role}"