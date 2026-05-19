from django.urls import path
from .views import ConfirmerRepasView, RepasListCreateView, RepasDetailView, AnalyserRepasView

urlpatterns = [
    path('',                          RepasListCreateView.as_view(), name='repas-list'),
    path('<int:repas_id>/',            RepasDetailView.as_view(),     name='repas-detail'),
    #path('<int:repas_id>/composants/', RepasComponentView.as_view(),  name='repas-composants'),
    path('analyser/',                  AnalyserRepasView.as_view(),   name='repas-analyser'),
    path('confirmer/',                 ConfirmerRepasView.as_view(),  name='repas-confirmer'),
]