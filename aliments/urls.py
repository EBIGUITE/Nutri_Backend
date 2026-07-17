from django.urls import path
from .views import ListeRecettesView

urlpatterns = [
    path(
        'recettes/',
        ListeRecettesView.as_view(),
        name='liste-recettes'
    ),
]