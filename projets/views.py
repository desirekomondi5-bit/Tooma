from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Projet, MembreProjet
from .forms import ProjetForm
from . import services
from accounts.models import CustomUser
from taches.models import Tache
from taches.services import changer_statut
from django.http import HttpResponse



@login_required
def liste_projets(request):
    # Récupère directement les projets dont l'utilisateur est membre,
    # avec préchargement du chef (pour éviter N requêtes)
    projets = Projet.objects.filter(membres__utilisateur=request.user).select_related('chef').distinct()
    return render(request, 'projets/liste.html', {'projets': projets})


@login_required
def creer_projet(request):
    """Formulaire de création d'un projet."""
    if request.method == 'POST':
        form = ProjetForm(request.POST)
        if form.is_valid():
            projet = services.creer_projet(
                nom=form.cleaned_data['nom'],
                description=form.cleaned_data['description'],
                couleur=form.cleaned_data['couleur'],
                chef=request.user,
                date_limite=form.cleaned_data['date_limite']
            )
            # Le service creer_projet s'occupe déjà d'ajouter l'utilisateur comme membre
            # Ne PAS ajouter MembreProjet ici (suppression de la ligne en trop)
            messages.success(request, f"Projet '{projet.nom}' créé avec succès.")
            return redirect('liste_projets')
    else:
        form = ProjetForm()
    return render(request, 'projets/creer.html', {'form': form})

@login_required
def detail_projet(request, pk):
    """Affiche le détail d'un projet : infos, tâches, membres."""
    projet = get_object_or_404(Projet, pk=pk)

    # Vérifier que l'utilisateur est membre du projet
    if not MembreProjet.objects.filter(projet=projet, utilisateur=request.user).exists():
        messages.error(request, "Vous n'avez pas accès à ce projet.")
        return redirect('liste_projets')

    membres = MembreProjet.objects.filter(projet=projet).select_related('utilisateur')
    taches = Tache.objects.filter(projet=projet).order_by('ordre').select_related('assigne_a', 'cree_par')
    # Vérifier si l'utilisateur peut gérer les membres (chef ou admin)
    user_can_manage = MembreProjet.objects.filter(projet=projet, utilisateur=request.user, role='chef').exists() or request.user.is_superuser

    # Utilisateurs disponibles pour ajout (non déjà membres)
    membres_ids = membres.values_list('utilisateur_id', flat=True)
    utilisateurs_disponibles = CustomUser.objects.exclude(id__in=membres_ids)

    context = {
        'projet': projet,
        'membres': membres,
        'taches': taches,
        'user_can_manage': user_can_manage,
        'utilisateurs_disponibles': utilisateurs_disponibles,
    }
    return render(request, 'projets/detail.html', context)


@login_required
def ajouter_membre(request, pk):
    """
    Ajoute un membre au projet.
    URL: /projets/<pk>/membres/ajouter/
    """
    projet = get_object_or_404(Projet, pk=pk)

    # Vérifier les droits : chef du projet ou super admin
    if not MembreProjet.objects.filter(projet=projet, utilisateur=request.user, role='chef').exists() and not request.user.is_superuser:
        messages.error(request, "Vous n'êtes pas autorisé à ajouter des membres.")
        return redirect('detail_projet', pk=projet.pk)

    if request.method == 'POST':
        utilisateur_id = request.POST.get('utilisateur')
        role = request.POST.get('role', 'membre')
        if utilisateur_id:
            utilisateur = get_object_or_404(CustomUser, pk=utilisateur_id)
            # Vérifier qu'il n'est pas déjà membre
            if not MembreProjet.objects.filter(projet=projet, utilisateur=utilisateur).exists():
                MembreProjet.objects.create(projet=projet, utilisateur=utilisateur, role=role)
                messages.success(request, f"{utilisateur.username} a été ajouté au projet.")
            else:
                messages.warning(request, "Cet utilisateur est déjà membre.")
        else:
            messages.error(request, "Aucun utilisateur sélectionné.")
    return redirect('detail_projet', pk=projet.pk)


@login_required
def retirer_membre(request, pk, user_pk):
    """
    Retire un membre du projet.
    URL: /projets/<pk>/membres/retirer/<user_pk>/
    """
    projet = get_object_or_404(Projet, pk=pk)
    utilisateur = get_object_or_404(CustomUser, pk=user_pk)

    # Vérifier les droits
    if not MembreProjet.objects.filter(projet=projet, utilisateur=request.user, role='chef').exists() and not request.user.is_superuser:
        messages.error(request, "Vous n'êtes pas autorisé à retirer des membres.")
        return redirect('detail_projet', pk=projet.pk)

    # Empêcher de retirer soi-même
    if utilisateur == request.user:
        messages.error(request, "Vous ne pouvez pas vous retirer vous-même.")
        return redirect('detail_projet', pk=projet.pk)

    MembreProjet.objects.filter(projet=projet, utilisateur=utilisateur).delete()
    messages.success(request, f"{utilisateur.username} a été retiré du projet.")
    return redirect('detail_projet', pk=projet.pk)


@login_required
def archiver_projet(request, pk):
    """Permet d'archiver un projet (changement de statut)."""
    projet = get_object_or_404(Projet, pk=pk)

    # Seul le chef ou admin peut archiver
    if not MembreProjet.objects.filter(projet=projet, utilisateur=request.user, role='chef').exists() and not request.user.is_superuser:
        messages.error(request, "Vous n'êtes pas autorisé à archiver ce projet.")
        return redirect('detail_projet', pk=projet.pk)

    services.archiver_projet(projet)
    messages.success(request, f"Le projet '{projet.nom}' a été archivé.")
    return redirect('liste_projets')

@login_required
def kanban_projet(request, pk):
    """
    Affiche le tableau Kanban des tâches du projet.
    """
    projet = get_object_or_404(Projet, pk=pk)
    
    # Vérifier l'accès
    if not MembreProjet.objects.filter(projet=projet, utilisateur=request.user).exists():
        messages.error(request, "Vous n'avez pas accès à ce projet.")
        return redirect('liste_projets')
    
    # Récupérer toutes les tâches du projet, triées par ordre
    taches = Tache.objects.filter(projet=projet).order_by('ordre')
    
    # Grouper par statut
    taches_a_faire = taches.filter(statut='a_faire')
    taches_en_cours = taches.filter(statut='en_cours')
    taches_en_revision = taches.filter(statut='en_revision')
    taches_terminees = taches.filter(statut='terminee')
    
    context = {
        'projet': projet,
        'taches_a_faire': taches_a_faire,
        'taches_en_cours': taches_en_cours,
        'taches_en_revision': taches_en_revision,
        'taches_terminees': taches_terminees,
    }
    return render(request, 'projets/kanban.html', context)

from taches.services import changer_statut
from django.http import HttpResponse


@login_required
def changer_statut_kanban(request, pk):
    """
    Vue appelée par HTMX pour changer le statut d'une tâche,
    puis retourne le Kanban complet.
    """
    # 1. Récupérer la tâche à partir de son identifiant (pk)
    tache = get_object_or_404(Tache, pk=pk)

    # 2. Vérifier que l'utilisateur connecté a le droit de voir cette tâche
    #    (il doit être membre du projet)
    if not MembreProjet.objects.filter(projet=tache.projet, utilisateur=request.user).exists():
        return HttpResponse("Accès interdit", status=403)

    # 3. Si la requête est POST (c'est le cas avec HTMX)
    if request.method == 'POST':
        # Récupérer le nouveau statut envoyé dans le champ "statut"
        nouveau_statut = request.POST.get('statut')
        if nouveau_statut:
            # Appeler le service qui change le statut (dans taches/services.py)
            from taches.services import changer_statut
            try:
                changer_statut(tache, nouveau_statut, request.user)
            except Exception as e:
                return HttpResponse(f"Erreur : {str(e)}", status=400)

    # 4. Une fois le statut changé, on retourne le tableau Kanban complet
    #    mais pour ne pas dupliquer le code, on appelle la vue kanban_projet
    return kanban_projet(request, pk=tache.projet.pk)

@login_required
def modifier_projet(request, pk):
    projet = get_object_or_404(Projet, pk=pk)
    
    # Vérifier que l'utilisateur est chef du projet (ou admin)
    if not MembreProjet.objects.filter(projet=projet, utilisateur=request.user, role='chef').exists() and not request.user.is_superuser:
        messages.error(request, "Vous n'êtes pas autorisé à modifier ce projet.")
        return redirect('detail_projet', pk=projet.pk)
    
    if request.method == 'POST':
        form = ProjetForm(request.POST, instance=projet)
        if form.is_valid():
            form.save()
            messages.success(request, f"Projet '{projet.nom}' mis à jour.")
            return redirect('detail_projet', pk=projet.pk)
    else:
        form = ProjetForm(instance=projet)
    
    return render(request, 'projets/modifier.html', {'form': form, 'projet': projet})

@login_required
def supprimer_projet(request, pk):
    projet = get_object_or_404(Projet, pk=pk)
    
    # Seul le chef ou admin peut supprimer
    if not MembreProjet.objects.filter(projet=projet, utilisateur=request.user, role='chef').exists() and not request.user.is_superuser:
        messages.error(request, "Vous n'êtes pas autorisé à supprimer ce projet.")
        return redirect('detail_projet', pk=projet.pk)
    
    if request.method == 'POST':
        nom_projet = projet.nom
        projet.delete()
        messages.success(request, f"Projet '{nom_projet}' supprimé.")
        return redirect('liste_projets')
    
    return render(request, 'projets/supprimer.html', {'projet': projet})