from django.urls import path
from .views import SuiviNutritionnelView, RepasHistoryView

urlpatterns = [
    path('suivi/',      SuiviNutritionnelView.as_view(), name='suivi'),
    path('historique/', RepasHistoryView.as_view(),         name='historique'),
]