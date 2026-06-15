from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_notifications, name='liste_notifications'),
    path('marquer/<int:pk>/', views.marquer_lu, name='marquer_lu'),
    path('marquer-tout/', views.marquer_tout_lu, name='marquer_tout_lu'),
]