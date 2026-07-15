from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions

from .models import RecetteLocale


class ListeRecettesView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):

        #recettes = RecetteLocale.objects.all()
        recettes = RecetteLocale.objects.exclude(nom='Beignets haricot')

        data = [
            recette.serialize()
            for recette in recettes
        ]

        return Response(data)
