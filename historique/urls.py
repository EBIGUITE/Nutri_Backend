from django.urls import path
from .views import SuiviNutritionnelView, JourneeHistoryView

urlpatterns = [
    path('suivi/',      SuiviNutritionnelView.as_view(), name='suivi'),
    path('historique/', JourneeHistoryView.as_view(),    name='historique'),
]