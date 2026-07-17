from django.shortcuts import render
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import JourneeHistory
from repas.models import Journee
from django.utils import timezone
from datetime import timedelta


class SuiviNutritionnelView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        aujourd_hui = timezone.now().date()
        
        # Trouve le lundi de la semaine en cours
        lundi = aujourd_hui - timedelta(days=aujourd_hui.weekday())
        # Trouve le dimanche de la semaine en cours
        dimanche = lundi + timedelta(days=6)

        journees = Journee.objects.filter(
            user=request.user,
            date__gte=lundi,
            date__lte=dimanche,
        ).order_by('-date')

        return Response(
            [j.serialize() for j in journees],
            status=status.HTTP_200_OK
        )


class JourneeHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Récupère l'historique des consultations de journées du patient connecté"""
        historique = JourneeHistory.objects.filter(
            user=request.user
        ).order_by('-consulte_le')

        if not historique.exists():
            return Response(
                {"message": "Aucune journée consultée récemment."},
                status=status.HTTP_200_OK
            )
        return Response(
            [h.serialize() for h in historique],
            status=status.HTTP_200_OK
        )
