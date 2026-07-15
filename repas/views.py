from django.shortcuts import render
from django.utils import timezone
from django.db import transaction
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Journee, MomentRepas, MomentRepasRecette
from .serializers import (
    JourneeSerializer,
    JourneeDetailSerializer,
    MomentRepasRecetteSerializer,
    MomentRepasRecetteCreateSerializer,
    JourneeSimulationSerializer
)
from aliments.models import RecetteLocale
from .analyse_recette import analyser_recette_pour_patient
from .analyse_journee import analyser_journee_complete


def normaliser_verdict(verdict_brut):
    """Normalise le verdict en une clé sans accents."""
    v = verdict_brut.lower()
    if 'deconseill' in v or 'déconseill' in v:
        return 'deconseille'
    elif 'surveill' in v:
        return 'a_surveiller'
    elif 'recommand' in v:
        return 'recommande'
    return 'a_surveiller'


class JourneeListCreateView(APIView):
    """
    GET /api/repas/journees/ - Liste toutes les journées de l'utilisateur
    POST /api/repas/journees/ - Crée une nouvelle journée pour aujourd'hui
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        journees = Journee.objects.filter(user=request.user).order_by('-date')
        serializer = JourneeSerializer(journees, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        from datetime import date
        journee_date = request.data.get('date', str(date.today()))

        journee_existante = Journee.objects.filter(
            user=request.user,
            date=journee_date
        ).first()

        if journee_existante:
            return Response({
                'message': 'Une journée existe déjà pour cette date',
                'journee': JourneeSerializer(journee_existante).data
            }, status=status.HTTP_200_OK)

        with transaction.atomic():
            journee = Journee.objects.create(
                user=request.user,
                date=journee_date
            )
            for moment in ['petit_dejeuner', 'dejeuner', 'collation', 'diner']:
                MomentRepas.objects.create(journee=journee, moment=moment)

        serializer = JourneeDetailSerializer(journee)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class JourneeDetailView(APIView):
    """
    GET /api/repas/journees/{id}/ - Détail d'une journée
    DELETE /api/repas/journees/{id}/ - Supprime une journée
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_journee(self, journee_id, user):
        try:
            return Journee.objects.get(id=journee_id, user=user)
        except Journee.DoesNotExist:
            return None

    def get(self, request, journee_id):
        journee = self.get_journee(journee_id, request.user)
        if not journee:
            return Response({'error': 'Journée non trouvée'}, status=status.HTTP_404_NOT_FOUND)
        serializer = JourneeDetailSerializer(journee)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, journee_id):
        journee = self.get_journee(journee_id, request.user)
        if not journee:
            return Response({'error': 'Journée non trouvée'}, status=status.HTTP_404_NOT_FOUND)
        journee.delete()
        return Response({'message': 'Journée supprimée'}, status=status.HTTP_200_OK)


class AjouterRecetteAMomentView(APIView):
    """
    POST /api/repas/journees/{journee_id}/moments/{moment}/recettes/
    Ajoute une recette à un moment spécifique avec analyse IA
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, journee_id, moment):
        try:
            journee = Journee.objects.get(id=journee_id, user=request.user)
        except Journee.DoesNotExist:
            return Response({'error': 'Journée non trouvée'}, status=status.HTTP_404_NOT_FOUND)

        try:
            moment_repas = MomentRepas.objects.get(journee=journee, moment=moment)
        except MomentRepas.DoesNotExist:
            return Response({'error': 'Moment non trouvé'}, status=status.HTTP_404_NOT_FOUND)

        serializer = MomentRepasRecetteCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        recette_id = serializer.validated_data['recette_id']

        try:
            recette = RecetteLocale.objects.get(id=recette_id)
        except RecetteLocale.DoesNotExist:
            return Response({'error': 'Recette non trouvée'}, status=status.HTTP_404_NOT_FOUND)

        if MomentRepasRecette.objects.filter(moment=moment_repas, recette=recette).exists():
            return Response({
                'error': 'Cette recette est déjà ajoutée pour ce moment'
            }, status=status.HTTP_400_BAD_REQUEST)

        analyse_result = analyser_recette_pour_patient(recette_id, request.user)

        if not analyse_result['success']:
            return Response({
                'error': analyse_result.get('error', 'Erreur lors de l\'analyse')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        with transaction.atomic():
            analyse_data = analyse_result.get('analyse', {})

            # Normalise le verdict avant sauvegarde
            verdict_normalise = normaliser_verdict(
                analyse_data.get('verdict', 'a_surveiller')
            )

            moment_recette = MomentRepasRecette.objects.create(
                moment=moment_repas,
                recette=recette,
                verdict=verdict_normalise,
                raisons=analyse_data.get('raisons', []),
                conseils=analyse_data.get('conseils', []),
                analyse_complete=analyse_data
            )

            alternatives_noms = analyse_data.get('alternatives', [])
            if alternatives_noms:
                for alt_nom in alternatives_noms:
                    alt_recette = RecetteLocale.objects.filter(nom__icontains=alt_nom).first()
                    if alt_recette:
                        moment_recette.alternatives.add(alt_recette)

        serializer = MomentRepasRecetteSerializer(moment_recette)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class SupprimerRecetteMomentView(APIView):
    """
    DELETE /api/repas/journees/{journee_id}/moments/{moment}/recettes/{recette_id}/
    Supprime une recette d'un moment
    """
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, journee_id, moment, recette_id):
        try:
            journee = Journee.objects.get(id=journee_id, user=request.user)
            moment_repas = MomentRepas.objects.get(journee=journee, moment=moment)
            moment_recette = MomentRepasRecette.objects.get(
                moment=moment_repas,
                recette_id=recette_id
            )
        except (Journee.DoesNotExist, MomentRepas.DoesNotExist, MomentRepasRecette.DoesNotExist):
            return Response({'error': 'Élément non trouvé'}, status=status.HTTP_404_NOT_FOUND)

        moment_recette.delete()
        return Response({'message': 'Recette supprimée du moment'}, status=status.HTTP_200_OK)


class SimulerJourneeView(APIView):
    """
    POST /api/repas/journees/simulator/
    Simule une journée complète et génère le verdict global
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        from datetime import date

        serializer = JourneeSimulationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        journee_date = request.data.get('date', str(date.today()))

        journee, created = Journee.objects.get_or_create(
            user=request.user,
            date=journee_date
        )

        if not created:
            for moment in journee.moments.all():
                moment.recettes_analysees.all().delete()

        if created:
            for moment in ['petit_dejeuner', 'dejeuner', 'collation', 'diner']:
                MomentRepas.objects.create(journee=journee, moment=moment)

        with transaction.atomic():
            for moment_key, recette_ids in serializer.validated_data.items():
                moment_repas = journee.moments.get(moment=moment_key)

                for recette_id in recette_ids:
                    recette = RecetteLocale.objects.get(id=recette_id)
                    analyse_result = analyser_recette_pour_patient(recette_id, request.user)

                    if analyse_result['success']:
                        analyse_data = analyse_result.get('analyse', {})

                        # Normalise le verdict
                        verdict_normalise = normaliser_verdict(
                            analyse_data.get('verdict', 'a_surveiller')
                        )

                        moment_recette = MomentRepasRecette.objects.create(
                            moment=moment_repas,
                            recette=recette,
                            verdict=verdict_normalise,
                            raisons=analyse_data.get('raisons', []),
                            conseils=analyse_data.get('conseils', []),
                            analyse_complete=analyse_data
                        )

                        alternatives_noms = analyse_data.get('alternatives', [])
                        for alt_nom in alternatives_noms:
                            alt_recette = RecetteLocale.objects.filter(nom__icontains=alt_nom).first()
                            if alt_recette:
                                moment_recette.alternatives.add(alt_recette)

        analyse_journee_result = analyser_journee_complete(journee)

        if analyse_journee_result['success']:
            analyse_ia = analyse_journee_result.get('analyse_ia', {})
            journee.verdict_global = analyse_journee_result['verdict_global']
            journee.analyse_global = analyse_ia.get('resume', '')
            journee.suggestions = analyse_ia.get('suggestions_ajustement', [])
            journee.save()

        serializer = JourneeDetailSerializer(journee)
        return Response({
            **serializer.data,
            'simulation_analysis': analyse_journee_result
        }, status=status.HTTP_201_CREATED)


class AnalyseJourneeView(APIView):
    """
    GET /api/repas/journees/{journee_id}/analyse/
    Récupère l'analyse complète d'une journée
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, journee_id):
        try:
            journee = Journee.objects.get(id=journee_id, user=request.user)
        except Journee.DoesNotExist:
            return Response({'error': 'Journée non trouvée'}, status=status.HTTP_404_NOT_FOUND)

        # Réanalyse toutes les recettes avec la pathologie actuelle
        for moment_repas in journee.moments.all():
            for moment_recette in moment_repas.recettes_analysees.all():
                analyse_result = analyser_recette_pour_patient(
                    moment_recette.recette.id, request.user
                )
                if analyse_result['success']:
                    analyse_data = analyse_result.get('analyse', {})

                    # Normalise le verdict
                    verdict_normalise = normaliser_verdict(
                        analyse_data.get('verdict', 'a_surveiller')
                    )

                    moment_recette.verdict = verdict_normalise
                    moment_recette.raisons = analyse_data.get('raisons', [])
                    moment_recette.conseils = analyse_data.get('conseils', [])
                    moment_recette.analyse_complete = analyse_data
                    moment_recette.save()

        # Recalcule le verdict global
        analyse_result = analyser_journee_complete(journee)
        if analyse_result['success']:
            analyse_ia = analyse_result.get('analyse_ia', {})
            journee.verdict_global = analyse_result['verdict_global']
            journee.analyse_global = analyse_ia.get('resume', '')
            journee.suggestions = analyse_ia.get('suggestions_ajustement', [])
            journee.save()

        serializer = JourneeDetailSerializer(journee)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AnalyserRecetteView(APIView):
    """
    GET /api/repas/recettes/{recette_id}/analyse/
    Analyse une recette pour le patient connecté
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, recette_id):
        try:
            recette = RecetteLocale.objects.get(id=recette_id)
        except RecetteLocale.DoesNotExist:
            return Response({'error': 'Recette non trouvée'}, status=status.HTTP_404_NOT_FOUND)

        analyse_result = analyser_recette_pour_patient(recette_id, request.user)

        if not analyse_result['success']:
            return Response({
                'error': analyse_result.get('error', 'Erreur lors de l\'analyse')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({
            'recette': recette.serialize(),
            'analyse': analyse_result.get('analyse', {}),
            'pathologie_patient': request.user.pathologie
        }, status=status.HTTP_200_OK)