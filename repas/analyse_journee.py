import json
from groq import Groq
from django.conf import settings

client = Groq(api_key=settings.GROQ_API_KEY)


def analyser_journee_complete(journee):
    """
    Analyse la journée complète et génère un verdict global
    """
    try:
        # Récupère tous les moments avec leurs recettes analysées
        moments_data = []
        verdicts_recettes = {
            'recommande': 0,
            'a_surveiller': 0,
            'deconseille': 0
        }
        
        for moment in journee.moments.all():
            moment_info = {
                "moment": moment.get_moment_display(),
                "recettes": []
            }
            
            for recette_analyse in moment.recettes_analysees.all():
                moment_info["recettes"].append({
                    "nom": recette_analyse.recette.nom,
                    "verdict": recette_analyse.verdict,
                    "raisons": recette_analyse.raisons,
                    "conseils": recette_analyse.conseils
                })
                
                # Compte les verdicts
                #if recette_analyse.verdict in verdicts_recettes:
                    #verdicts_recettes[recette_analyse.verdict] += 1

                verdict_normalise = recette_analyse.verdict.lower()
                if 'deconseill' in verdict_normalise:
                    verdicts_recettes['deconseille'] += 1
                elif 'surveill' in verdict_normalise:
                    verdicts_recettes['a_surveiller'] += 1
                elif 'recommand' in verdict_normalise:
                    verdicts_recettes['recommande'] += 1
            
            moments_data.append(moment_info)
        
        # Calcul du verdict global basé sur les verdicts individuels
        verdict_global = calculer_verdict_global(verdicts_recettes)
        
        # Appel IA pour l'analyse détaillée et suggestions
        analyse_ia = appeler_groq_analyse_journee(
            journee,
            moments_data,
            verdicts_recettes,
            verdict_global
        )
        
        return {
            "success": True,
            "verdict_global": verdict_global,
            "analyse_ia": analyse_ia,
            "moments_data": moments_data,
            "stats": verdicts_recettes
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": f"Erreur lors de l'analyse de journée : {str(e)}"
        }


def calculer_verdict_global(verdicts_recettes):
    """
    Calcule le verdict global basé sur les verdicts individuels
    Règles:
    - 1+ déconseillé → journée déconseillée
    - 2+ à surveiller → journée à surveiller
    - Sinon → équilibrée
    """
    if verdicts_recettes['deconseille'] >= 1:
        return 'deconseille'
    elif verdicts_recettes['a_surveiller'] >= 2:
        return 'a_surveiller'
    else:
        return 'equilibre'


def appeler_groq_analyse_journee(journee, moments_data, verdicts, verdict_global):
    """
    Appelle Groq pour une analyse détaillée de la journée
    """
    try:
        contexte = construire_contexte_journee(journee, moments_data, verdicts)
        prompt = construire_prompt_journee(contexte, verdict_global)
        
        # Appel Groq
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=2000
        )
        
        reponse_texte = response.choices[0].message.content
        analyse = parser_reponse_journee(reponse_texte)
        return analyse
        
    except Exception as e:
        return {
            "resume": f"Erreur lors de l'analyse : {str(e)}",
            "points_cles": [],
            "suggestions_ajustement": []
        }


def construire_contexte_journee(journee, moments_data, verdicts):
    """
    Construit le contexte complet pour l'analyse de journée
    """
    pathologie_texte = {
        'diabete': 'Diabète',
        'hypertension': 'Hypertension',
        'obesite': 'Obésité',
        'none': 'Pas de condition spécifique'
    }
    
    contexte = {
        "date": str(journee.date),
        "patient": {
            "pathologie": pathologie_texte.get(journee.user.pathologie, journee.user.pathologie),
            "age": journee.user.age,
            "poids": journee.user.poids,
            "taille": journee.user.taille,
            "allergies": journee.user.allergies if journee.user.allergies else "Aucune"
        },
        "moments": moments_data,
        "statistiques": {
            "total_recettes": sum(verdicts.values()),
            "recommandees": verdicts['recommande'],
            "a_surveiller": verdicts['a_surveiller'],
            "deconseillees": verdicts['deconseille']
        }
    }
    
    return contexte


def construire_prompt_journee(contexte, verdict_global):
    """
    Construit le prompt pour l'analyse cumulée de la journée sans calories/grammes
    """
    verdict_affichage = {
        'equilibre': '✅ ÉQUILIBRÉ',
        'a_surveiller': '⚠️ À SURVEILLER',
        'deconseille': '❌ DÉCONSEILLÉ'
    }
    
    prompt = f"""Tu es un nutritionniste expert spécialisé en cuisine camerounaise.
Évalue la journée alimentaire complète suivante d'un point de vue qualitatif, sans aucune mention de calories ou de grammes.

ANALYSE DE JOURNÉE ALIMENTAIRE COMPLÈTE

Date: {contexte['date']}
Patient:
- Pathologie: {contexte['patient']['pathologie']}
- Âge: {contexte['patient']['age']} ans
- Poids: {contexte['patient']['poids']} kg
- Taille: {contexte['patient']['taille']} cm
- Allergies: {contexte['patient']['allergies']}

REPAS DE LA JOURNÉE:
"""
    
    for moment in contexte['moments']:
        prompt += f"\n{moment['moment'].upper()}:"
        for recette in moment['recettes']:
            prompt += f"\n  - {recette['nom']} [{recette['verdict'].upper()}]"
    
    prompt += f"""

STATISTIQUES DES PLATS:
- Total recettes: {contexte['statistiques']['total_recettes']}
- Recommandées: {contexte['statistiques']['recommandees']}
- À surveiller: {contexte['statistiques']['a_surveiller']}
- Déconseillées: {contexte['statistiques']['deconseillees']}

VERDICT GLOBAL AUTOMATIQUE DU SYSTÈME: {verdict_affichage.get(verdict_global, verdict_global)}

DEMANDES:
1. Donne un RÉSUMÉ général (2-3 sentences) qualitatif de la journée alimentaire du patient.
2. Identifie les 3 POINTS CLÉS importants (qualités, défauts de la journée).
3. Propose 3-4 SUGGESTIONS D'AJUSTEMENT concrètes (ex: ajouter plus de légumes, remplacer tel plat par tel autre, boire de la bouillie de mil sans sucre).
4. Donne une NOTE globale de 0-10 pour la qualité de l'équilibre de cette journée.

RÉPONDS UNIQUEMENT EN JSON valide (sans fioritures ni balises markdown de type ```json):
{{
    "resume": "Résumé général de la journée",
    "points_cles": [
        "Point clé 1",
        "Point clé 2",
        "Point clé 3"
    ],
    "suggestions_ajustement": [
        "Suggestion 1",
        "Suggestion 2",
        "Suggestion 3"
    ],
    "note_equilibre": 7,
    "verdict_confirme": "ÉQUILIBRÉ|À SURVEILLER|DÉCONSEILLÉ",
    "explication_verdict": "Explication détaillée du verdict"
}}"""
    
    return prompt


def parser_reponse_journee(reponse_texte):
    """
    Parse la réponse JSON de l'analyse de journée
    """
    try:
        debut = reponse_texte.find('{')
        fin = reponse_texte.rfind('}') + 1
        
        if debut != -1 and fin > debut:
            json_str = reponse_texte[debut:fin]
            analyse = json.loads(json_str)
            return analyse
        else:
            return {
                "resume": reponse_texte[:300],
                "points_cles": ["Analyse partiellement disponible"],
                "suggestions_ajustement": ["Consultez votre médecin"],
                "note_equilibre": 5,
                "verdict_confirme": "À SURVEILLER",
                "raw_response": reponse_texte
            }
    except json.JSONDecodeError:
        return {
            "resume": reponse_texte[:300],
            "points_cles": ["Erreur de parsing"],
            "suggestions_ajustement": ["Consultez votre médecin"],
            "note_equilibre": 5,
            "verdict_confirme": "À SURVEILLER",
            "raw_response": reponse_texte
        }
