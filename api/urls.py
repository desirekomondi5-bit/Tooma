from django.urls import path
from .views import ProjetListAPIView, ProjetDetailAPIView, TacheListCreateAPIView, TacheDetailAPIView

urlpatterns = [
    # Projets
    path('projets/', ProjetListAPIView.as_view(), name='api_projets'),
    path('projets/<int:pk>/', ProjetDetailAPIView.as_view(), name='api_projet_detail'),
    path('projets/<int:projet_pk>/taches/', TacheListCreateAPIView.as_view(), name='api_taches'),
    path('taches/<int:pk>/', TacheDetailAPIView.as_view(), name='api_tache_detail'),
]