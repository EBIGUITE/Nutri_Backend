"""
views_home.py
--------------
Endpoint pour la page d'accueil dynamique : conseil du jour, basé sur la
dernière analyse de journée du patient.

URL dans repas/urls.py :
    path('accueil/', AccueilView.as_view(), name='accueil'),
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions

from .models import Journee


class AccueilView(APIView):
    """
    GET /api/repas/accueil/

    Retourne :
        { "conseil_du_jour": "..." }
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user

        derniere_journee = Journee.objects.filter(
            user=user
        ).exclude(analyse_global='').order_by('-date').first()

        if derniere_journee and derniere_journee.analyse_global:
            conseil_du_jour = derniere_journee.analyse_global
        else:
            conseil_du_jour = (
                "Composez votre première journée alimentaire pour recevoir "
                "des conseils personnalisés basés sur votre profil."
            )

        return Response({
            "conseil_du_jour": conseil_du_jour,
        }, status=status.HTTP_200_OK)