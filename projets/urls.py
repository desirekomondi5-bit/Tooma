from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_projets, name='liste_projets'),
    path('creer/', views.creer_projet, name='creer_projet'),
    path('<int:pk>/', views.detail_projet, name='detail_projet'),
    path('<int:pk>/membres/ajouter/', views.ajouter_membre, name='ajouter_membre'),
    path('<int:projet_pk>/membres/retirer/<int:user_pk>/', views.retirer_membre, name='retirer_membre'),
    path('<int:pk>/kanban/', views.kanban_projet, name='kanban_projet'),
    path('tache/<int:pk>/changer-statut/', views.changer_statut_kanban, name='changer_statut_kanban'),
    path('<int:pk>/modifier/', views.modifier_projet, name='modifier_projet'),
    path('<int:pk>/supprimer/', views.supprimer_projet, name='supprimer_projet'),
]