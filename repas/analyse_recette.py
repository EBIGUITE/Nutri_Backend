import json
from groq import Groq
from django.conf import settings
from aliments.models import RecetteLocale

client = Groq(api_key=settings.GROQ_API_KEY)


def obtenir_contexte_complet_recette(recette, patient):
    """
    Construit le contexte complet pour l'analyse IA
    Inclut : recette, ingrédients, patient, historique
    """
    # Historique récent du patient
    from .models import MomentRepasRecette
    historique_recent = MomentRepasRecette.objects.filter(
        moment__journee__user=patient
    ).order_by('-created_at')[:5]
    
    recettes_recentes = [
        {
            "nom": m.recette.nom,
            "date": str(m.moment.journee.date),
            "verdict": m.verdict
        }
        for m in historique_recent
    ]
    
    # Contexte patient
    pathologie_texte = {
        'diabete': 'Diabète - risques : sucres simples, index glycémique élevé',
        'hypertension': 'Hypertension - risques : sodium, graisses saturées',
        'obesite': 'Obésité - risques : aliments gras, friture, excès énergétiques',
        'none': 'Aucune condition chronique'
    }
    
    contexte = {
        "recette": {
            "nom": recette.nom,
            "description": recette.description,
            "categorie": recette.get_categorie_display(),
            "ingrédients": [
                {
                    "nom": ing.ingredient.nom,
                }
                for ing in recette.ingredients_recette.all()
            ]
        },
        "patient": {
            "pathologie": pathologie_texte.get(patient.pathologie, patient.pathologie),
            "age": patient.age,
            "poids": patient.poids,
            "taille": patient.taille,
            "allergies": patient.allergies if patient.allergies else "Aucune",
            "historique_recent": recettes_recentes
        },
        "alternatives_disponibles": [
            alt.nom for alt in recette.alternatives.all()
        ]
    }
    
    return contexte


def analyser_recette_pour_patient(recette_id, patient):
    """
    Analyse une recette pour un patient spécifique via l'IA
    Retourne : verdict, raisons, conseils, alternatives
    """
    try:
        recette = RecetteLocale.objects.get(id=recette_id)
        contexte = obtenir_contexte_complet_recette(recette, patient)
        
        # Construction du prompt pour Groq
        prompt = construire_prompt_analyse(contexte, patient.pathologie)
        
        # Appel à l'IA
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=1500
        )
        
        # Extraction de la réponse
        reponse_texte = response.choices[0].message.content
        
        # Parsing du JSON de la réponse
        analyse = parser_reponse_ia(reponse_texte)
        
        return {
            "success": True,
            "recette_id": recette_id,
            "recette_nom": recette.nom,
            "patient_pathologie": patient.pathologie,
            "analyse": analyse,
            "contexte": contexte  # Pour debug
        }
    
    except RecetteLocale.DoesNotExist:
        return {
            "success": False,
            "error": f"Recette {recette_id} non trouvée"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Erreur lors de l'analyse : {str(e)}"
        }


def construire_prompt_analyse(contexte, pathologie):
    """
    Construit le prompt pour l'analyse IA sans calories ni grammes
    """
    prompt = f"""Tu es un nutritionniste expert spécialisé en cuisine camerounaise et en maladies chroniques.
Évalue ce plat de manière qualitative, sans mentionner de valeurs caloriques exactes ou de grammes.

RECETTE ANALYSÉE:
Nom: {contexte['recette']['nom']}
Description: {contexte['recette']['description']}
Catégorie: {contexte['recette']['categorie']}

INGRÉDIENTS DÉTAILLÉS:
"""
    
    for ing in contexte['recette']['ingrédients']:
        prompt += f"\n- {ing['nom']}"
    
    prompt += f"""

PROFIL DU PATIENT:
- Condition médicale: {contexte['patient']['pathologie']}
- Âge: {contexte['patient']['age']} ans
- Poids: {contexte['patient']['poids']} kg
- Taille: {contexte['patient']['taille']} cm
- Allergies: {contexte['patient']['allergies']}
- Repas récents: {json.dumps(contexte['patient']['historique_recent'], ensure_ascii=False, indent=2)}

ALTERNATIVES DISPONIBLES:
{', '.join(contexte['alternatives_disponibles']) if contexte['alternatives_disponibles'] else 'Aucune'}

DEMANDES:
1. Donne un VERDICT clair: "RECOMMANDÉ", "À SURVEILLER" ou "DÉCONSEILLÉ"
2. Explique les RAISONS basées sur les ingrédients, leur nature qualitative et la pathologie (ex: trop salé, trop gras, index glycémique élevé, bon apport en fibres)
3. Donne 3-4 CONSEILS PRATIQUES et concrets
4. Propose des ALTERNATIVES si le plat pose un risque
5. Donne des ASTUCES DE PRÉPARATION adaptées (ex: réduire l'huile rouge, ne pas ajouter de cube d'assaisonnement)

RÉPONDS UNIQUEMENT EN JSON valide (pas de texte avant ou après, pas de balises markdown ```json):
{{
    "verdict": "RECOMMANDÉ|À SURVEILLER|DÉCONSEILLÉ",
    "raisons": ["raison 1", "raison 2", "raison 3"],
    "conseils": ["conseil pratique 1", "conseil pratique 2", "conseil pratique 3"],
    "astuces_preparation": "Description détaillée des modifications de préparation",
    "alternatives": ["Recette alternative 1", "Recette alternative 2"],
    "resume": "Résumé court (2-3 phrases) de l'analyse",
    "score_sante": 0-10
}}"""
    
    return prompt


def parser_reponse_ia(reponse_texte):
    """
    Parse la réponse JSON de l'IA
    """
    try:
        # Cherche le JSON dans la réponse
        debut = reponse_texte.find('{')
        fin = reponse_texte.rfind('}') + 1
        
        if debut != -1 and fin > debut:
            json_str = reponse_texte[debut:fin]
            analyse = json.loads(json_str)
            return analyse
        else:
            # Fallback si pas de JSON trouvé
            return {
                "verdict": "À SURVEILLER",
                "raisons": ["Analyse non disponible"],
                "conseils": ["Consultez votre médecin"],
                "astuces_preparation": "Non disponible",
                "alternatives": [],
                "resume": reponse_texte[:200],
                "score_sante": 5,
                "raw_response": reponse_texte
            }
    except json.JSONDecodeError:
        return {
            "verdict": "À SURVEILLER",
            "raisons": ["Erreur de parsing"],
            "conseils": ["Consultez votre médecin"],
            "astuces_preparation": "Non disponible",
            "alternatives": [],
            "resume": reponse_texte[:200],
            "score_sante": 5,
            "raw_response": reponse_texte
        }
