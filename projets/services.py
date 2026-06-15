from django.core.exceptions import ValidationError
from .models import Projet, MembreProjet

from .models import Projet, MembreProjet

def creer_projet(nom, description, couleur, chef, date_limite=None):
    """
    Crée un projet et ajoute le chef comme membre avec le rôle 'chef'.
    """
    projet = Projet.objects.create(
        nom=nom,
        description=description,
        couleur=couleur,
        chef=chef,
        date_limite=date_limite,
        statut='actif'
    )
    # Ajout unique du créateur en tant que membre chef
    MembreProjet.objects.create(
        projet=projet,
        utilisateur=chef,
        role='chef'
    )
    return projet

def ajouter_membre(projet, utilisateur, role=MembreProjet.ROLE_MEMBRE):
    """
    Ajoute un membre à un projet.
    Vérifie qu'il n'est pas déjà membre.
    """
    if MembreProjet.objects.filter(projet=projet, utilisateur=utilisateur).exists():
        raise ValidationError("Cet utilisateur est déjà membre de ce projet.")

    return MembreProjet.objects.create(
        utilisateur=utilisateur,
        projet=projet,
        role=role
    )


def retirer_membre(projet, utilisateur):
    """
    Retire un membre d'un projet.
    Le chef ne peut pas être retiré.
    """
    if projet.chef == utilisateur:
        raise ValidationError("Le chef du projet ne peut pas être retiré.")

    MembreProjet.objects.filter(
        projet=projet,
        utilisateur=utilisateur
    ).delete()


def archiver_projet(projet, utilisateur):
    """
    Archive un projet.
    Seul le chef peut archiver.
    """
    if projet.chef != utilisateur:
        raise ValidationError("Seul le chef peut archiver ce projet.")

    projet.statut = Projet.STATUT_ARCHIVE
    projet.save()

    return projet