def notifications_non_lues(request):
    """
    Rend le nombre de notifications non lues
    disponible dans tous les templates.
    """
    if request.user.is_authenticated:
        count = request.user.notifications.filter(lu=False).count()
        return {'notifications_non_lues': count}
    return {'notifications_non_lues': 0}