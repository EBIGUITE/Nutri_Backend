from django.shortcuts import render
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Repas, RepasComponent
from .serializers import RepasSerializer, RepasComponentSerializer
from historique.models import RepasHistory
from .services import analyser_repas_preliminaire, calculer_repas_final
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
#from recommendations.models import Recommendation


#Liste et création de repas 
class RepasListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Récupère tous les repas du patient connecté"""
        repas = Repas.objects.filter(user=request.user).order_by('-date')
        return Response(
            [m.serialize() for m in repas],
            status=status.HTTP_200_OK
        )
    # def post(self, request):
    #     """Crée un nouveau repas"""
    #     serializer = RepasSerializer(data=request.data)
    #     if serializer.is_valid():
    #         repas = serializer.save(user=request.user)

    #         #Enregistrement automatique dans l'historique
    #         RepasHistory.objects.create(
    #             user=request.user,
    #             repas=repas,
    #             #calories=repas.total_calories,
    #             #date=repas.date
    #         )

    #         return Response(
    #             repas.serialize(),
    #             status=status.HTTP_201_CREATED
    #         )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Détail, modification, suppression d'un repas ─────────
class RepasDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_repas(self, repas_id, user):
        try:
            return Repas.objects.get(id=repas_id, user=user)
        except Repas.DoesNotExist:
            return None

    def get(self, request, repas_id):
        meal = self.get_repas(repas_id, request.user)
        if not meal:
            return Response({'error': 'Repas non trouvé'}, status=status.HTTP_404_NOT_FOUND)
        return Response(meal.serialize(), status=status.HTTP_200_OK)

    def put(self, request, repas_id):
        repas = self.get_repas(repas_id, request.user)
        if not repas:
            return Response({'error': 'Repas non trouvé'}, status=status.HTTP_404_NOT_FOUND)
        serializer = RepasSerializer(repas, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(repas.serialize(), status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, repas_id):
        repas = self.get_repas(repas_id, request.user)
        if not repas:
            return Response({'error': 'Repas non trouvé'}, status=status.HTTP_404_NOT_FOUND)
        repas.delete()
        return Response({'message': 'Repas supprimé'}, status=status.HTTP_200_OK)


# ─── Ajout de composants à un repas ───────────────────────
# class RepasComponentView(APIView):
#     permission_classes = [permissions.IsAuthenticated]

#     def post(self, request, repas_id):
#         """Ajoute un composant à un repas"""
#         try:
#             meal = Repas.objects.get(id=repas_id, user=request.user)
#         except Repas.DoesNotExist:
#             return Response({'error': 'Repas non trouvé'}, status=status.HTTP_404_NOT_FOUND)

#         serializer = RepasComponentSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save(repas=meal)
#             meal.calculer_calories()
#             return Response(meal.serialize(), status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        #ANALYSE PRELIMINAIRE

class AnalyserRepasView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request):
        nom_plat   = request.data.get('nom')
        image_file = request.FILES.get('image')

        if not nom_plat and not image_file:
            return Response(
                {'error': 'Fournissez un nom de plat ou une image'},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            resultat = analyser_repas_preliminaire(
                nom_plat=nom_plat,
                image_file=image_file
            )
            return Response(resultat)
        except Exception as e:
            return Response({'error': str(e)}, status=500)


# ── ÉTAPE 2 — Calcul final après confirmation utilisateur ─────────────────────
class ConfirmerRepasView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        nom_repas  = request.data.get('nom_repas')
        ingredients = request.data.get('ingredients')  # liste [{nom, quantite_g}]

        if not nom_repas or not ingredients:
            return Response(
                {'error': 'nom_repas et ingredients sont requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Calcul nutritionnel final
        resultat = calculer_repas_final(request.user, nom_repas, ingredients)

        # Sauvegarde le repas en base
        repas = Repas.objects.create(
            user=request.user,
            nom=nom_repas,
            total_calories=resultat['total_calories'],
            notes=request.data.get('notes', '')
        )

        # Sauvegarde chaque composant
        for comp in resultat['composants']:
            RepasComponent.objects.create(
                repas=repas,
                nom=comp['nom'],
                quantite=comp['quantite'],
                calories=comp['calories'],
                proteines=comp['proteines'],
                glucides=comp['glucides'],
                lipides=comp['lipides'],
            )

        # Historique
        RepasHistory.objects.create(user=request.user, repas=repas)

        return Response({
            **resultat,
            'repas_id': repas.id,
        }, status=status.HTTP_201_CREATED)