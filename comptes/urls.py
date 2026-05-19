from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    UserRegisterView,
    UserLoginView,
    UserProfileView,
    DoctorRegisterView,
    DoctorLoginView,
    DoctorPatientListView,
)

urlpatterns = [
    # Patient
    path('patient/inscription/', UserRegisterView.as_view(),    name='patient-inscription'),
    path('patient/connexion/',   UserLoginView.as_view(),       name='patient-connexion'),
    path('patient/profil/',      UserProfileView.as_view(),     name='patient-profil'),
    path('token/refresh/',       TokenRefreshView.as_view(),    name='token-refresh'),

    # Médecin
    path('medecin/inscription/', DoctorRegisterView.as_view(),  name='medecin-inscription'),
    path('medecin/connexion/',   DoctorLoginView.as_view(),     name='medecin-connexion'),
    path('medecin/<int:doctor_id>/patients/', DoctorPatientListView.as_view(), name='medecin-patients'),
]