from django.shortcuts import render
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import SuiviNutritionnel, RepasHistory


class SuiviNutritionnelView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Récupère le suivi nutritionnel du patient connecté"""
        suivis = SuiviNutritionnel.objects.filter(
            user=request.user
        ).order_by('-date')
        return Response(
            [s.serialize() for s in suivis],
            status=status.HTTP_200_OK
        )


class RepasHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Récupère l'historique des repas du patient connecté"""
        historique = RepasHistory.objects.filter(
            user=request.user
        ).order_by('-consulte_le')

        if not historique.exists():
            return Response(
                {"message": "Aucun repas consulté récemment."},
                status=status.HTTP_200_OK
            )
        return Response(
            [h.serialize() for h in historique],
            status=status.HTTP_200_OK
        )
