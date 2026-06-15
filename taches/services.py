from django.core.exceptions import ValidationError
from .models import Tache, Commentaire
from notifications.models import Notification

def creer_tache(titre, description, projet, cree_par, priorite, date_limite, assigne_a=None):
    """
    Crée une tâche dans un projet.
    Si la tâche est assignée — crée une notification.
    """
    tache = Tache.objects.create(
        titre=titre,
        description=description,
        projet=projet,
        cree_par=cree_par,
        priorite=priorite,
        date_limite=date_limite,
        assigne_a=assigne_a
    )

    if assigne_a and assigne_a != cree_par:
        Notification.objects.create(
            destinataire=assigne_a,
            message=f"{cree_par.username} vous a assigné la tâche : {titre}",
            type_notification=Notification.TYPE_ASSIGNATION,
            lien=f"/taches/{tache.id}/"
        )

    return tache


def changer_statut(tache, nouveau_statut, modifie_par):
    """
    Change le statut d'une tâche.
    Notifie le créateur si la tâche est terminée.
    """
    if nouveau_statut not in dict(Tache.STATUT_CHOICES):
        raise ValidationError("Statut invalide.")

    ancien_statut = tache.statut
    tache.statut = nouveau_statut
    tache.save()

    if nouveau_statut == Tache.STATUT_TERMINEE and tache.cree_par != modifie_par:
        Notification.objects.create(
            destinataire=tache.cree_par,
            message=f"{modifie_par.username} a terminé la tâche : {tache.titre}",
            type_notification=Notification.TYPE_STATUT,
            lien=f"/taches/{tache.id}/"
        )

    return tache


def ajouter_commentaire(tache, auteur, contenu):
    """
    Ajoute un commentaire sur une tâche.
    Notifie les personnes concernées.
    """
    if not contenu.strip():
        raise ValidationError("Le commentaire ne peut pas être vide.")

    commentaire = Commentaire.objects.create(
        tache=tache,
        auteur=auteur,
        contenu=contenu
    )

    if tache.assigne_a and tache.assigne_a != auteur:
        Notification.objects.create(
            destinataire=tache.assigne_a,
            message=f"{auteur.username} a commenté la tâche : {tache.titre}",
            type_notification=Notification.TYPE_COMMENTAIRE,
            lien=f"/taches/{tache.id}/"
        )

    return commentaire