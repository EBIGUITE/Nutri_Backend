from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    UserRegisterView,
    UserLoginView,
    UserProfileView,
)

urlpatterns = [
    # Patient
    path('patient/inscription/', UserRegisterView.as_view(),    name='patient-inscription'),
    path('patient/connexion/',   UserLoginView.as_view(),       name='patient-connexion'),
    path('patient/profil/',      UserProfileView.as_view(),     name='patient-profil'),
    path('token/refresh/',       TokenRefreshView.as_view(),    name='token-refresh'),

]