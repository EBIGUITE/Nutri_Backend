from django.urls import path
from .views import RecommendationListView #RecommendationMarkReadView

urlpatterns = [
    path('',              RecommendationListView.as_view(),    name='recommandations'),
    #path('<int:reco_id>/lue/', RecommendationMarkReadView.as_view(), name='reco-lue'),
]