from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import InscriptionForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from .forms import CustomUserChangeForm
from django.contrib.auth.forms import PasswordChangeForm
from notifications.models import Notification


def inscription(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Compte créé avec succès. Connectez-vous.')
            return redirect('login')
    else:
        form = InscriptionForm()
    return render(request, 'accounts/inscription.html', {'form': form})
@login_required
def profil(request):
    """Affiche le profil de l'utilisateur en mode lecture seule."""
    notifications_non_lues = Notification.objects.filter(
        destinataire=request.user, 
        lu=False
    ).count()
    
    context = {
        'notifications_non_lues': notifications_non_lues,
    }
    return render(request, 'accounts/profil.html', context)

@login_required
def modifier_profil(request):
    """Permet de modifier les informations du profil."""
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre profil a été mis à jour.")
            return redirect('profil')
    else:
        form = CustomUserChangeForm(instance=request.user)
    
    return render(request, 'accounts/modifier_profil.html', {'form': form})

@login_required
def changer_mot_de_passe(request):
    """Permet de changer le mot de passe."""
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Garde la connexion
            messages.success(request, "Votre mot de passe a été modifié.")
            return redirect('profil')
        else:
            messages.error(request, "Erreur. Vérifiez votre mot de passe.")
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'accounts/changer_mot_de_passe.html', {'form': form})