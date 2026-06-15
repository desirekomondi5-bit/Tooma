from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Tache
from .forms import TacheForm
from projets.models import Projet, MembreProjet
from . import services


@login_required
def creer_tache(request, projet_pk):
    projet = get_object_or_404(Projet, pk=projet_pk)

    if not MembreProjet.objects.filter(projet=projet, utilisateur=request.user).exists():
        messages.error(request, "Vous n'avez pas accès à ce projet.")
        return redirect('liste_projets')

    if request.method == 'POST':
        form = TacheForm(request.POST, projet=projet)      # ← MODIFICATION
        if form.is_valid():
            tache = services.creer_tache(
                titre=form.cleaned_data['titre'],
                description=form.cleaned_data['description'],
                projet=projet,
                cree_par=request.user,
                priorite=form.cleaned_data['priorite'],
                date_limite=form.cleaned_data['date_limite'],
                assigne_a=form.cleaned_data['assigne_a']
            )
            messages.success(request, f"Tâche '{tache.titre}' créée.")
            return redirect('detail_projet', pk=projet.pk)
    else:
        form = TacheForm(projet=projet)                    # ← MODIFICATION

    return render(request, 'taches/creer.html', {'form': form, 'projet': projet})


@login_required
def detail_tache(request, pk):
    """
    Afficher le détail d'une tâche + ses commentaires.
    """
    tache = get_object_or_404(
        Tache.objects.select_related('projet', 'assigne_a', 'cree_par')
                     .prefetch_related('commentaires__auteur'),
        pk=pk
    )
    # Vérifier l'accès
    if not MembreProjet.objects.filter(projet=tache.projet, utilisateur=request.user).exists():
        messages.error(request, "Vous n'avez pas accès à cette tâche.")
        return redirect('liste_projets')

    commentaires = tache.commentaires.all()  # déjà préchargés avec leur auteur

    if request.method == 'POST':
        contenu = request.POST.get('contenu', '').strip()
        if contenu:
            services.ajouter_commentaire(
                tache=tache,
                auteur=request.user,
                contenu=contenu
            )
            messages.success(request, "Commentaire ajouté.")
            return redirect('detail_tache', pk=tache.pk)
        else:
            messages.warning(request, "Le commentaire ne peut pas être vide.")

    return render(request, 'taches/detail.html', {
        'tache': tache,
        'commentaires': commentaires
    })

@login_required
def changer_statut(request, pk):
    """
    Changer le statut d'une tâche (reçoit un POST avec 'statut').
    """
    tache = get_object_or_404(Tache, pk=pk)

    if not MembreProjet.objects.filter(projet=tache.projet, utilisateur=request.user).exists():
        messages.error(request, "Vous n'avez pas accès à cette tâche.")
        return redirect('liste_projets')

    if request.method == 'POST':
        nouveau_statut = request.POST.get('statut')
        if nouveau_statut:
            try:
                services.changer_statut(tache, nouveau_statut, request.user)
                messages.success(request, "Statut mis à jour.")
            except Exception as e:
                messages.error(request, f"Erreur : {str(e)}")
        else:
            messages.warning(request, "Aucun statut sélectionné.")
    else:
        messages.warning(request, "Requête invalide.")

    return redirect('detail_tache', pk=tache.pk)

@login_required
def modifier_tache(request, pk):
    tache = get_object_or_404(Tache, pk=pk)
    
    # Vérifier que l'utilisateur est membre du projet (pour modifier)
    if not MembreProjet.objects.filter(projet=tache.projet, utilisateur=request.user).exists():
        messages.error(request, "Vous n'avez pas accès à cette tâche.")
        return redirect('liste_projets')
    
    if request.method == 'POST':
        form = TacheForm(request.POST, instance=tache, projet=tache.projet)
        if form.is_valid():
            form.save()
            messages.success(request, "Tâche modifiée avec succès.")
            return redirect('detail_tache', pk=tache.pk)
    else:
        form = TacheForm(instance=tache, projet=tache.projet)
    
    return render(request, 'taches/modifier.html', {'form': form, 'tache': tache})

@login_required
def mes_taches(request):
    """
    Affiche les tâches où l'utilisateur est soit assigné, soit créateur.
    """
    taches = Tache.objects.filter(
        Q(assigne_a=request.user) | Q(cree_par=request.user)
    ).select_related('projet', 'assigne_a', 'cree_par')

    return render(request, 'taches/mes_taches.html', {
        'taches': taches
    })
    
@login_required
def supprimer_tache(request, pk):
    tache = get_object_or_404(Tache, pk=pk)
    
    # Vérifier les droits : seul le créateur ou un chef de projet peut supprimer
    if not (tache.cree_par == request.user or 
            MembreProjet.objects.filter(projet=tache.projet, utilisateur=request.user, role='chef').exists() or
            request.user.is_superuser):
        messages.error(request, "Vous n'êtes pas autorisé à supprimer cette tâche.")
        return redirect('detail_tache', pk=tache.pk)
    
    if request.method == 'POST':
        tache.delete()
        messages.success(request, "Tâche supprimée.")
        return redirect('detail_projet', pk=tache.projet.pk)
    
    return render(request, 'taches/supprimer.html', {'tache': tache})