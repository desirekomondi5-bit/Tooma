from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Notification

@login_required
def liste_notifications(request):
    """
    Affiche toutes les notifications de l'utilisateur, les plus récentes en premier.
    """
    notifications = Notification.objects.filter(destinataire=request.user).order_by('-date_creation')
    return render(request, 'notifications/liste.html', {'notifications': notifications})

@login_required
def marquer_lu(request, pk):
    """
    Marque une notification comme lue.
    """
    notification = get_object_or_404(Notification, pk=pk, destinataire=request.user)
    notification.lu = True
    notification.save()
    return redirect('liste_notifications')

@login_required
def marquer_tout_lu(request):
    """
    Marque toutes les notifications de l'utilisateur comme lues.
    """
    Notification.objects.filter(destinataire=request.user, lu=False).update(lu=True)
    return redirect('liste_notifications')