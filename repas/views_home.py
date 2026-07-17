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
from datetime import date, timedelta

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
        aujourd_hui = date.today()
        lundi = aujourd_hui - timedelta(days=aujourd_hui.weekday())
        dimanche = lundi + timedelta(days=6)

        # Journées de la semaine en cours
        journees = Journee.objects.filter(
            user=user,
            date__gte=lundi,
            date__lte=dimanche,
        )

        total = journees.count()
        equilibrees = journees.filter(verdict_global='equilibre').count()
        a_surveiller = journees.filter(verdict_global='a_surveiller').count()
        deconseillees = journees.filter(verdict_global='deconseille').count()

        return Response({
            "total_journees": total,
            "equilibrees": equilibrees,
            "a_surveiller": a_surveiller,
            "deconseillees": deconseillees,
        }, status=status.HTTP_200_OK)