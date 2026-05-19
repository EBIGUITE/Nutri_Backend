from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status, permissions
from .models import Recommendation
from .serializers import RecommendationSerializer


class RecommendationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Récupère toutes les recommandations du patient"""
        recommandations = Recommendation.objects.filter(user=request.user)
        return Response(
            [r.serialize() for r in recommandations],
            status=status.HTTP_200_OK
        )

    def post(self, request):
        """Crée une recommandation (utilisé par le médecin)"""
        serializer = RecommendationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


#class RecommendationMarkReadView(APIView):
    #permission_classes = [permissions.IsAuthenticated]

    #def patch(self, request, reco_id):
        #"""Marque une recommandation comme lue"""
        #try:
            #reco = Recommendation.objects.get(id=reco_id, user=request.user)
            #reco.est_lue = True
            #reco.save()
            #return Response(reco.serialize(), status=status.HTTP_200_OK)
        #except Recommendation.DoesNotExist:
            #return Response({'error': 'Recommandation non trouvée'}, status=status.HTTP_404_NOT_FOUND)