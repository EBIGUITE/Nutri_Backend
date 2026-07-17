from django.urls import path
from .views import (
    JourneeListCreateView, JourneeDetailView,
    AjouterRecetteAMomentView, SupprimerRecetteMomentView,
    SimulerJourneeView, AnalyseJourneeView,
    AnalyserRecetteView
)
from .views_reconnaissance import ReconnaissancePhotoView
from .views_home import AccueilView

urlpatterns = [
    # Nouvelles APIs - Journées alimentaires
    path('journees/',                           JourneeListCreateView.as_view(),    name='journee-list-create'),
    path('journees/<int:journee_id>/',          JourneeDetailView.as_view(),        name='journee-detail'),
    path('journees/<int:journee_id>/analyse/',  AnalyseJourneeView.as_view(),       name='journee-analyse'),
    
    # Ajouter/supprimer recettes à un moment
    path('journees/<int:journee_id>/moments/<str:moment>/recettes/',
          AjouterRecetteAMomentView.as_view(),
          name='ajouter-recette-moment'),
    
    path('journees/<int:journee_id>/moments/<str:moment>/recettes/<int:recette_id>/',
          SupprimerRecetteMomentView.as_view(),
          name='supprimer-recette-moment'),
    
    # Simulation de journée complète
    path('journees/simulator/',                 SimulerJourneeView.as_view(),       name='journee-simulator'),
    
    # Analyse recette isolée
    path('recettes/<int:recette_id>/analyse/',  AnalyserRecetteView.as_view(),      name='recette-analyse'),

     path('reconnaitre-photo/', ReconnaissancePhotoView.as_view(), name='reconnaitre-photo'),

     #Conseil
     path('accueil/', AccueilView.as_view(), name='accueil'),
]
