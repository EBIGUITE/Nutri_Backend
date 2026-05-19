import requests
import base64
import json
from groq import Groq
from django.conf import settings

client = Groq(api_key=settings.GROQ_API_KEY)


# ──────────────────────────────────────────────────────────
# API Ninjas — Valeurs nutritionnelles d'un ingrédient
# ──────────────────────────────────────────────────────────
def obtenir_nutrition_open_food_facts(nom_ingredient):
    try:
        url = "https://world.openfoodfacts.org/cgi/search.pl"
        params = {
            "search_terms": nom_ingredient,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 1,
            "fields": "nutriments",
        }
        response = requests.get(url, params=params, timeout=15)
        data = response.json()
        produits = data.get("products", [])

        for produit in produits:
            n = produit.get("nutriments", {})
            cal = n.get("energy-kcal_100g") or n.get("energy_100g", 0)
            if cal and float(cal) > 0:
                return {
                    "nom":       nom_ingredient,
                    "calories":  float(cal),
                    "proteines": float(n.get("proteins_100g",      0) or 0),
                    "glucides":  float(n.get("carbohydrates_100g", 0) or 0),
                    "lipides":   float(n.get("fat_100g",           0) or 0),
                    "source":    "Open Food Facts",
                }
    except Exception:
        pass
    return None


# ──────────────────────────────────────────────────────────
# Base locale — Cherche dans ta BD camerounaise
# ──────────────────────────────────────────────────────────
def rechercher_base_locale(nom):
    """Cherche dans ta base de données locale"""
    try:
        from aliments.models import RecetteLocale, Ingredient

        # Cherche dans les recettes complètes
        recette = RecetteLocale.objects.filter(
            nom__icontains=nom
        ).first()
        if not recette:
            recette = RecetteLocale.objects.filter(
                nom_alternatif__icontains=nom
            ).first()

        if recette:
            return {
                "nom":       recette.nom,
                "calories":  recette.calories_par_100g,
                "proteines": recette.proteines_par_100g,
                "glucides":  recette.glucides_par_100g,
                "lipides":   recette.lipides_par_100g,
                "source":    "Base locale Cameroun",
                "conseil":   recette.conseil_medical,
            }

        # Cherche dans les ingrédients simples
        ingredient = Ingredient.objects.filter(
            nom__icontains=nom
        ).first()
        if ingredient:
            return {
                "nom":       ingredient.nom,
                "calories":  ingredient.calories,
                "proteines": ingredient.proteines,
                "glucides":  ingredient.glucides,
                "lipides":   ingredient.lipides,
                "source":    "Base locale Cameroun",
            }
    except Exception:
        pass
    return None


# ──────────────────────────────────────────────────────────
# Estimation Groq — Dernier recours
# ──────────────────────────────────────────────────────────
def estimer_par_groq(nom):
    """Groq estime les valeurs nutritionnelles"""
    try:
        prompt = f"""
        Valeurs nutritionnelles pour 100g de "{nom}" (aliment africain possible).
        Réponds UNIQUEMENT en JSON sans texte avant ou après :
        {{"nom": "{nom}", "calories": 0, "proteines": 0, "glucides": 0, "lipides": 0}}
        Remplace les 0 par des valeurs numériques réalistes.
        """
        reponse = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=0.1,
        )
        texte = reponse.choices[0].message.content.strip()
        texte = texte.replace('```json', '').replace('```', '').strip()
        data  = json.loads(texte)
        data["source"] = "Estimation IA"
        return data
    except Exception:
        return {
            "nom": nom, "calories": 0,
            "proteines": 0, "glucides": 0,
            "lipides": 0, "source": "Non trouvé"
        }


# ──────────────────────────────────────────────────────────
# Fonction principale de recherche nutritionnelle
# ──────────────────────────────────────────────────────────
def obtenir_nutrition(nom_ingredient):
    """
    Ordre de priorité :
    1. Base locale camerounaise
    2. API 
    3. Estimation Groq
    """
    # Niveau 1 — Base locale
    resultat = rechercher_base_locale(nom_ingredient)
    if resultat:
        return resultat

    # Niveau 2 — API Ninjas
    # Traduit en anglais pour API Ninjas si nécessaire
    nom_en = traduire_en_anglais(nom_ingredient)
    resultat = obtenir_nutrition_open_food_facts(nom_en)
    if resultat:
        resultat["nom"] = nom_ingredient  # garde le nom français
        return resultat

    # Niveau 3 — Groq estime
    return estimer_par_groq(nom_ingredient)


# ──────────────────────────────────────────────────────────
# Traduction fr → en pour API Ninjas
# ──────────────────────────────────────────────────────────
def traduire_en_anglais(nom_fr):
    """
    Traduit le nom de l'ingrédient en anglais
    pour optimiser la recherche dans API Ninjas
    """
    traductions = {
        "oeuf": "egg",
        "œuf": "egg",
        "plantain": "plantain",
        "riz": "rice",
        "poulet": "chicken",
        "boeuf": "beef",
        "bœuf": "beef",
        "poisson": "fish",
        "tomate": "tomato",
        "oignon": "onion",
        "ail": "garlic",
        "huile de palme": "palm oil",
        "arachides": "peanuts",
        "manioc": "cassava",
        "igname": "yam",
        "gombo": "okra",
        "épinards": "spinach",
        "haricots": "beans",
        "maïs": "corn",
        "banane": "banana",
        "lait": "milk",
        "pain": "bread",
    }

    nom_lower = nom_fr.lower().strip()
    return traductions.get(nom_lower, nom_fr)


# ──────────────────────────────────────────────────────────
# Groq identifie les ingrédients d'un plat par son nom
# ──────────────────────────────────────────────────────────
def identifier_ingredients_par_nom(nom_plat):
    """
    Groq liste les ingrédients typiques d'un plat camerounais/africain.
    Le prompt est fortement contextualisé avec des exemples concrets.
    """
    contexte_camerounais = """
Tu es un expert culinaire camerounais. Tu connais parfaitement :
- Ndolé : feuilles de ndolé amères, crevettes séchées, arachides, viande de bœuf, huile de palme, oignon, ail
- Eru : feuilles d'eru hachées, waterleaf, crevettes fumées, huile de palme, viande fumée
- Sanga (Sangah) : maïs concassé, haricots rouges, feuilles de manioc, huile de palme
- Mbanga soup : noix de palme (okok), poisson fumé, épices locales
- Bouillie de mil : farine de mil, eau, sucre, lait
- Koki : haricots noir-œil, huile de palme, feuilles de bananier
- Kondre : plantain vert, chèvre, épices
- Beignets haricots : haricots noir-œil, oignon, huile de friture
- Miondo (bâton de manioc) : manioc fermenté
- Fufu corn : farine de maïs fermentée
- Kwacoco : macabo râpé, crevettes, huile de palme
- Okok : feuilles d'okok, graine de courge, crevettes, huile de palme
"""

    try:
        prompt = f"""
{contexte_camerounais}

Liste les ingrédients typiques du plat : "{nom_plat}"
Si tu ne le reconnais pas exactement, propose les ingrédients les plus proches.

Réponds UNIQUEMENT en JSON valide :
{{
    "nom_plat": "{nom_plat}",
    "ingredients": [
        {{"nom": "ingrédient 1", "quantite_g": 100}},
        {{"nom": "ingrédient 2", "quantite_g": 50}}
    ]
}}

Donne des quantités réalistes pour une portion normale (1 personne).
"""
        reponse = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.2,
        )
        texte = reponse.choices[0].message.content.strip()
        texte = texte.replace('```json', '').replace('```', '').strip()
        return json.loads(texte)

    except Exception:
        return {
            "nom_plat": nom_plat,
            "ingredients": [{"nom": nom_plat, "quantite_g": 100}]
        }

# ──────────────────────────────────────────────────────────
# Calcule les valeurs nutritionnelles d'une liste d'ingrédients
# ──────────────────────────────────────────────────────────
def calculer_nutrition_ingredients(ingredients):
    """
    Prend une liste d'ingrédients avec quantités
    et retourne les valeurs nutritionnelles calculées
    """
    composants     = []
    total_calories = 0
    total_prot     = 0
    total_gluc     = 0
    total_lip      = 0

    for ing in ingredients:
        nom      = ing.get("nom", "")
        #quantite = ing.get("quantite_g", 100)
        quantite = float(ing.get("quantite_g", 100))
        facteur  = quantite / 100

        infos = obtenir_nutrition(nom)

        # ── Sécuriser toutes les valeurs nutritionnelles ──────────────
        calories  = float(infos.get("calories",  0) or 0)
        proteines = float(infos.get("proteines", 0) or 0)
        glucides  = float(infos.get("glucides",  0) or 0)
        lipides   = float(infos.get("lipides",   0) or 0)

        #composant = {
            #"nom":       infos["nom"],
            #"quantite":  quantite,
            #"calories":  round(infos["calories"]  * facteur, 1),
            #"proteines": round(infos["proteines"] * facteur, 1),
           # "glucides":  round(infos["glucides"]  * facteur, 1),
            #"lipides":   round(infos["lipides"]   * facteur, 1),
            #"source":    infos.get("source", ""),
        #}

        composant = {
    "nom":       infos.get("nom", nom),
    "quantite":  quantite,
    "calories":  round(calories  * facteur, 1),
    "proteines": round(proteines * facteur, 1),
    "glucides":  round(glucides  * facteur, 1),
    "lipides":   round(lipides   * facteur, 1),
    "source":    infos.get("source", ""),
}


        composants.append(composant)

        total_calories += composant["calories"]
        total_prot     += composant["proteines"]
        total_gluc     += composant["glucides"]
        total_lip      += composant["lipides"]

    return {
        "composants":      composants,
        "total_calories":  round(total_calories, 1),
        "total_proteines": round(total_prot,     1),
        "total_glucides":  round(total_gluc,     1),
        "total_lipides":   round(total_lip,       1),
    }


# ──────────────────────────────────────────────────────────
# Conseils personnalisés selon la pathologie
# ──────────────────────────────────────────────────────────
def generer_conseils(user, composants, total_calories):
    """Génère des conseils adaptés à la pathologie du patient"""
    noms = ", ".join([c["nom"] for c in composants])

    prompt = f"""
    Patient : {user.prenom} {user.nom}
    Pathologie : {user.pathologie}
    Allergies : {user.allergies if user.allergies else 'Aucune'}
    Repas : {noms}
    Calories totales : {total_calories} kcal
    
    Donne une évaluation nutritionnelle en 3 points :
    1. Ce repas est-il adapté à sa pathologie ?
    2. Point positif du repas
    3. Conseil d'amélioration
    
    Réponds en français, bienveillant et simple. Maximum 4 phrases.
    """
    try:
        reponse = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.7,
        )
        return reponse.choices[0].message.content
    except Exception:
        return "Analyse nutritionnelle temporairement indisponible."


# ──────────────────────────────────────────────────────────
# ÉTAPE 1 — Analyse préliminaire (avant confirmation)
# ──────────────────────────────────────────────────────────
def analyser_repas_preliminaire(nom_plat=None, image_file=None):
    """
    ÉTAPE 1 du flux :
    Identifie les ingrédients et les propose à l'utilisateur
    AVANT qu'il confirme ou modifie
    """
    if nom_plat and not image_file:
        # Cherche d'abord dans la base locale
        base = rechercher_base_locale(nom_plat)
        if base and "ingredients" in base:
            return {
                "methode":     "nom",
                "nom_repas":   nom_plat,
                "ingredients": base["ingredients"],
                "source":      "Base locale",
            }

        # Sinon Groq liste les ingrédients
        resultat = identifier_ingredients_par_nom(nom_plat)

        prompt = f"""

        Liste UNIQUEMENT les ingrédients PRINCIPAUX du plat : "{nom_plat}"
        Ne pas inclure : oignon, ail, sel, poivre, eau, épices, cube Maggi
        — ce sont des condiments, pas des ingrédients principaux."""

        return {
            "methode":     "nom",
            "nom_repas":   resultat["nom_plat"],
            "ingredients": resultat["ingredients"],
            "source":      "Suggestion IA",
            "message":     "Vérifiez et confirmez les ingrédients"
        }
    
    elif image_file:
        try:
            image_data   = image_file.read()
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            mime_type    = "image/png" if image_file.name.lower().endswith('.png') else "image/jpeg"

            prompt = """
            Tu es un expert en cuisine camerounaise et africaine.
            Analyse cette photo de repas africain/camerounais.

            Plats camerounais courants que tu peux rencontrer :
            - Bouillie de mil : liquide jaunâtre/beige, texture lisse, servi chaud
            - Bouillie de maïs : liquide blanc/crème, texture épaisse
            - Ndolé : sauce verte foncée avec viande/crevettes
            - Eru : feuilles hachées très fines, couleur verte foncée, huile de palme rouge
            - Sanga : maïs et haricots mélangés, texture granuleuse
            - Riz blanc : grains blancs distincts
            - Plantain frit : tranches dorées/jaunes
            - Poulet DG : poulet avec plantain et légumes
            - Sauce gombo : sauce visqueuse verte/marron
            - Koki : gâteau de couleur jaune 
            - Kondre : plantain vert avec chèvre
            - Beignets haricots : beignets frits dorés
            Réponds UNIQUEMENT en JSON :
            {
                "nom_repas": "nom global du repas",
                "ingredients": [
                    {"nom": "aliment 1", "quantite_g": 100},
                    {"nom": "aliment 2", "quantite_g": 150}
                ]
            }
            """
            reponse = client.chat.completions.create(
                #model="llama-3.2-11b-vision-preview",
                model="meta-llama/llama-4-scout-17b-16e-instruct",
                messages=[{
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{mime_type};base64,{image_base64}"}
                        },
                        {"type": "text", "text": prompt}
                    ]
                }],
                max_tokens=400,
            )
            texte    = reponse.choices[0].message.content.strip()
            texte    = texte.replace('```json', '').replace('```', '').strip()
            resultat = json.loads(texte)

            # ── NOUVEAU : compléter avec les ingrédients du nom ──────────
            nom_detecte = resultat.get("nom_repas", "")
            if nom_detecte:
                complement = identifier_ingredients_par_nom(nom_detecte)
                ingredients_complets = complement.get("ingredients", [])
            else:
                ingredients_complets = resultat.get("ingredients", [])

        except Exception as e:
            return {
                "methode": "photo",
                "nom_repas": "Erreur",
                "ingredients": [],
                "source": "Erreur",
                "message": str(e)  # ← affiche la vraie erreur
            }

        return {
            "methode":     "photo",
            "nom_repas":   resultat.get("nom_repas", "Repas scanné"),
            "ingredients": resultat.get("ingredients", []),
            "source":      "Analyse photo IA",
            "message":     "Vérifiez et confirmez les ingrédients détectés"
        }

    # elif image_file:
    #     resultat = analyser_photo(image_file)
    #     return {
    #         "methode":     "photo",
    #         "nom_repas":   resultat.get("nom_repas", "Repas scanné"),
    #         "ingredients": resultat.get("ingredients", []),
    #         "source":      "Analyse photo IA",
    #         "message":     "Vérifiez et confirmez les ingrédients détectés"
    #     }


# ──────────────────────────────────────────────────────────
# ÉTAPE 2 — Calcul final (après confirmation)
# ──────────────────────────────────────────────────────────
def calculer_repas_final(user, nom_repas, ingredients_confirmes):
    """
    ÉTAPE 2 du flux :
    L'utilisateur a confirmé/modifié les ingrédients
    On calcule les valeurs nutritionnelles finales
    """
    nutrition = calculer_nutrition_ingredients(ingredients_confirmes)
    conseils  = generer_conseils(
        user,
        nutrition["composants"],
        nutrition["total_calories"]
    )

    return {
        "nom_repas":       nom_repas,
        "composants":      nutrition["composants"],
        "total_calories":  nutrition["total_calories"],
        "total_proteines": nutrition["total_proteines"],
        "total_glucides":  nutrition["total_glucides"],
        "total_lipides":   nutrition["total_lipides"],
        "conseils":        conseils,
    }