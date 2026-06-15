from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from projets.models import Projet, MembreProjet
from taches.models import Tache

@login_required
def index(request):
    # Récupérer l'utilisateur connecté
    user = request.user

    # 1. Projets dont l'utilisateur est membre
    projets_membre = MembreProjet.objects.filter(utilisateur=user).values_list('projet_id', flat=True)
    projets_actifs = Projet.objects.filter(
        id__in=projets_membre,
        statut='actif'
    ).count()
    
    # 2. Tâches assignées à l'utilisateur
    taches_en_cours = Tache.objects.filter(
        assigne_a=user,
        statut='en_cours'
    ).count()
    
    taches_terminees = Tache.objects.filter(
        assigne_a=user,
        statut='terminee'
    ).count()
    
    # 3. Mes tâches du jour (limitées à 5)
    aujourdhui = timezone.now().date()
    demain = aujourdhui + timedelta(days=1)
    taches_aujourdhui = Tache.objects.filter(
        assigne_a=user,
        date_limite__gte=aujourdhui,
        date_limite__lt=demain
    )[:5]
    
    # 4. Projets récents (5 derniers projets dont l'utilisateur est membre)
    projets_recents = Projet.objects.filter(
        id__in=projets_membre
    ).order_by('-date_creation')[:5]
    
    # 5. Tâches en retard (date limite dépassée et non terminées)
    maintenant = timezone.now()
    taches_en_retard = Tache.objects.filter(
        assigne_a=user,
        date_limite__lt=maintenant,
        statut__in=['a_faire', 'en_cours', 'en_revision']
    ).count()
    
    context = {
        'projets_actifs': projets_actifs,
        'taches_en_cours': taches_en_cours,
        'taches_terminees': taches_terminees,
        'taches_aujourdhui': taches_aujourdhui,
        'projets_recents': projets_recents,
        'taches_en_retard': taches_en_retard,
    }
    
    return render(request, 'dashboard/index.html', context)