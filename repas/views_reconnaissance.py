"""
views_reconnaissance.py
-----------------------
Endpoint de reconnaissance de plat par photo.
Modèle : MobileNetV2 — 3 classes : eru_fufu, puffpuff_beans, sanga

URL dans repas/urls.py :
    path('reconnaitre-photo/', ReconnaissancePhotoView.as_view(), name='reconnaitre-photo'),
"""

import os
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image as PILImage

from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser

from .models import Journee, MomentRepas, MomentRepasRecette
from .analyse_recette import analyser_recette_pour_patient
from aliments.models import RecetteLocale


# ── Chargement du modèle (une seule fois au démarrage) ───────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "cameroon_food_model.pth")

# Classes dans le même ordre qu'à l'entraînement
CLASSES = ["eru_fufu", "puffpuff_beans", "sanga"]

# Correspondance classe modèle → nom dans RecetteLocale
CLASSE_VERS_RECETTE = {
    "eru_fufu": "Eru",
    "puffpuff_beans": "Beignets haricot",
    "sanga": "Sanga",
}

# Transformations identiques à celles utilisées à l'entraînement
TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    ),
])


def charger_modele():
    """Charge le modèle MobileNetV2 avec les poids entraînés."""
    model = models.mobilenet_v2(weights=None)
    model.classifier = nn.Linear(model.last_channel, len(CLASSES))
    #model.classifier[1] = nn.Linear(model.last_channel, len(CLASSES))
    model.load_state_dict(torch.load(MODEL_PATH, map_location=torch.device("cpu")))
    model.eval()
    return model


# Chargement unique au démarrage du serveur
try:
    _MODEL = charger_modele()
    print(f"✅ Modèle de reconnaissance chargé : {MODEL_PATH}")
except Exception as e:
    _MODEL = None
    print(f"⚠️  Impossible de charger le modèle : {e}")


class ReconnaissancePhotoView(APIView):
    """
    POST /api/repas/reconnaitre-photo/

    Corps de la requête (multipart/form-data) :
        image       — fichier image du repas (JPEG / PNG)
        journee_id  — ID de la journée en cours
        moment      — moment du repas (petit_dejeuner, dejeuner, collation, diner)

    Réponse JSON : verdict complet
    """

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, *args, **kwargs):

        # ── 1. Validation des champs ──────────────────────────────────────────
        image = request.FILES.get("image")
        journee_id = request.data.get("journee_id")
        moment = request.data.get("moment")

        if not image:
            return Response({"error": "Champ 'image' manquant."}, status=status.HTTP_400_BAD_REQUEST)
        if not journee_id:
            return Response({"error": "Champ 'journee_id' manquant."}, status=status.HTTP_400_BAD_REQUEST)
        if not moment:
            return Response({"error": "Champ 'moment' manquant."}, status=status.HTTP_400_BAD_REQUEST)

        if image.content_type not in ("image/jpeg", "image/jpg", "image/png", "image/webp"):
            return Response({"error": "Format non supporté. Utilisez JPEG ou PNG."}, status=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

        # ── 2. Récupération journée et moment ─────────────────────────────────
        try:
            journee = Journee.objects.get(id=journee_id, user=request.user)
        except Journee.DoesNotExist:
            return Response({"error": "Journée non trouvée."}, status=status.HTTP_404_NOT_FOUND)

        try:
            moment_repas = MomentRepas.objects.get(journee=journee, moment=moment)
        except MomentRepas.DoesNotExist:
            return Response({"error": f"Moment '{moment}' non trouvé."}, status=status.HTTP_404_NOT_FOUND)

        # ── 3. Reconnaissance par le modèle MobileNetV2 ───────────────────────
        if _MODEL is None:
            return Response(
                {"error": "Le modèle de reconnaissance n'est pas disponible."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        try:
            img = PILImage.open(image).convert("RGB")
            tensor = TRANSFORM(img).unsqueeze(0)  # shape: [1, 3, 224, 224]

            with torch.no_grad():
                outputs = _MODEL(tensor)
                probabilities = torch.softmax(outputs, dim=1)[0]
                idx = int(torch.argmax(probabilities))
                confiance = float(probabilities[idx])
                classe_predite = CLASSES[idx]
            
            SEUIL_CONFIANCE = 0.70
            if confiance < SEUIL_CONFIANCE:
                return Response(
                    {
                        "error": f"Plat non reconnu. Reprenez la photo avec un meilleur éclairage (confiance : {int(confiance * 100)}%).",
                        "confiance": confiance,
                     },
        status=status.HTTP_422_UNPROCESSABLE_ENTITY,
    )

        except Exception as e:
            return Response(
                {"error": f"Erreur lors de l'analyse de l'image : {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # Correspondance classe → nom RecetteLocale
        nom_recette = CLASSE_VERS_RECETTE.get(classe_predite, classe_predite)

        # ── 4. Retrouver le plat dans RecetteLocale ───────────────────────────
        try:
            recette = RecetteLocale.objects.get(nom__iexact=nom_recette)
        except RecetteLocale.DoesNotExist:
            return Response(
                {
                    "error": f"Le plat reconnu '{nom_recette}' n'existe pas encore dans la base de données.",
                    "plat_reconnu": nom_recette,
                    "confiance": confiance,
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # ── 5. Vérifier doublons ──────────────────────────────────────────────
        if MomentRepasRecette.objects.filter(moment=moment_repas, recette=recette).exists():
            return Response(
                {
                    "error": f"'{nom_recette}' est déjà ajouté pour ce moment.",
                    "plat_reconnu": nom_recette,
                    "confiance": confiance,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ── 6. Analyse nutritionnelle (même moteur que le catalogue) ──────────
        analyse_result = analyser_recette_pour_patient(recette.id, request.user)

        if not analyse_result["success"]:
            return Response(
                {"error": analyse_result.get("error", "Erreur lors de l'analyse nutritionnelle.")},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # ── 7. Sauvegarde dans la journée ─────────────────────────────────────
        with transaction.atomic():
            analyse_data = analyse_result.get("analyse", {})

            moment_recette = MomentRepasRecette.objects.create(
                moment=moment_repas,
                recette=recette,
                verdict=analyse_data.get("verdict", "a_surveiller").lower()[:20],
                raisons=analyse_data.get("raisons", []),
                conseils=analyse_data.get("conseils", []),
                analyse_complete=analyse_data,
            )

            alternatives_noms = analyse_data.get("alternatives", [])
            for alt_nom in alternatives_noms:
                alt_recette = RecetteLocale.objects.filter(nom__icontains=alt_nom).first()
                if alt_recette:
                    moment_recette.alternatives.add(alt_recette)

        # ── 8. Réponse ────────────────────────────────────────────────────────
        return Response(
            {
                "plat_reconnu": nom_recette,
                "confiance": confiance,
                "analyse": moment_recette.serialize(),
            },
            status=status.HTTP_201_CREATED,
        )