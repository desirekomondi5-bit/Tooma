from django.urls import path
from . import views

urlpatterns = [
    path('', views.mes_taches, name='mes_taches'),
    path('creer/<int:projet_pk>/', views.creer_tache, name='creer_tache'),
    path('<int:pk>/', views.detail_tache, name='detail_tache'),
    path('<int:pk>/statut/', views.changer_statut, name='changer_statut'),
    path('<int:pk>/modifier/', views.modifier_tache, name='modifier_tache'),
    path('<int:pk>/supprimer/', views.supprimer_tache, name='supprimer_tache'),
]