"""
Script de seed pour remplir la table RecetteLocale
avec les 13 plats et les conseils nutritionnels du professionnel de santé.

UTILISATION :
1. Placer ce fichier à la racine du projet Django (au même niveau que manage.py)
2. Lancer : python seed_recettes.py
"""

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "nutri_project.settings")
django.setup()

from aliments.models import RecetteLocale


plats = [
    {
        "nom": "Omelette",
        "image": "assets/images/omelette.jpg",
        "categorie": "petit_dejeuner",
        "bon_pour_diabete": True,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": True,
        "conseil_diabete": "Excellente source de protéines. Cuire avec un filet d'huile et peu de sel. L'œuf à la coque est également recommandé.",
        "conseil_hypertension": "Recommandé si préparé avec peu de sel et un filet d'huile. Bonne source de protéines.",
        "conseil_obesite": "Recommandé si préparé avec peu d'huile et peu de sel. Privilégier la cuisson à la vapeur ou à la coque.",
    },
    {
        "nom": "Pain chargé",
        "image": "assets/images/pain.jpg",
        "categorie": "petit_dejeuner",
        "bon_pour_diabete": False,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": False,
        "conseil_diabete": "Préférer le pain complet en raison de la teneur en sucre du pain blanc. Le pain complet a un index glycémique plus bas.",
        "conseil_hypertension": "Pas de problème particulier. Il existe des pains complets non salés qui peuvent être privilégiés.",
        "conseil_obesite": "Préférer le pain complet. Éviter les garnitures grasses ou sucrées.",
    },
    {
        "nom": "Avocat",
        "image": "assets/images/avocat.jpg",
        "categorie": "tous",
        "bon_pour_diabete": True,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": False,
        "conseil_diabete": "Riche en bonnes graisses et en Oméga 3, bon pour le cœur. Consommer avec modération.",
        "conseil_hypertension": "Excellent choix grâce aux Oméga 3 qui favorisent la santé cardiovasculaire.",
        "conseil_obesite": "Calorique malgré ses bonnes graisses. Consommer avec modération — une demi-portion est suffisante.",
    },
    {
        "nom": "Bouillie de mil",
        "image": "assets/images/bouillie.jpg",
        "categorie": "petit_dejeuner",
        "bon_pour_diabete": False,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": True,
        "conseil_diabete": "Consommer sans sucre blanc. Si un édulcorant est prescrit, l'utiliser avec modération. Surveiller l'accompagnement et éviter les mauvaises graisses.",
        "conseil_hypertension": "Pas de restriction particulière. Éviter les mauvaises graisses notamment les huiles de friture utilisées en accompagnement.",
        "conseil_obesite": "Recommandé car c'est un repas à haute satiété. Prendre une portion moyenne dans un bol de taille standard. Vérifier les accompagnements et éviter les graisses.",
    },
    {
        "nom": "Ndolé",
        "image": "assets/images/Ndole.jpg",
        "categorie": "dejeuner",
        "bon_pour_diabete": True,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": False,
        "conseil_diabete": "Les légumes ne posent pas de problème. Surveiller les arachides qui sont grasses et l'huile utilisée.",
        "conseil_hypertension": "Les légumes sont recommandés. Surveiller la quantité de sel et d'huile. Les arachides contiennent des bonnes graisses.",
        "conseil_obesite": "Les légumes sont bons mais les arachides et l'huile représentent un apport calorique important. Réduire ces ingrédients.",
    },
    {
        "nom": "Plantain",
        "image": "assets/images/plantain.jpg",
        "categorie": "tous",
        "bon_pour_diabete": False,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": False,
        "conseil_diabete": "Consommer bouilli de préférence. Éviter le plantain trop mûr (peau noircie) qui est plus sucré. Le plantain non mûr est une meilleure alternative.",
        "conseil_hypertension": "Recommandé car riche en potassium, ce qui favorise la circulation sanguine. Préférer la version bouillie.",
        "conseil_obesite": "Ne pas faire frire — la friture constitue un apport calorique très élevé. Consommer bouilli uniquement.",
    },
    {
        "nom": "Eru",
        "image": "assets/images/eru.jpg",
        "categorie": "dejeuner",
        "bon_pour_diabete": False,
        "bon_pour_hypertension": False,
        "bon_pour_obesite": False,
        "conseil_diabete": "Grâce à sa teneur en fibres, il réduit l'absorption des glucides. Surveiller l'accompagnement : le fufu est très riche en glucides et doit être consommé en très petite quantité. Réduire la quantité d'huile car l'excès d'huile se transforme en glucose dans l'organisme.",
        "conseil_hypertension": "Surveiller la quantité de sel et de cube utilisés. Bien laver le poisson fumé qui est généralement salé. Éviter l'excès de graisses qui nuit aux vaisseaux sanguins.",
        "conseil_obesite": "Réduire significativement la quantité d'huile — utiliser le tiers de la quantité habituelle. Surveiller également l'accompagnement.",
    },
    {
        "nom": "Bouillon de poisson",
        "image": "assets/images/bouillon.jpg",
        "categorie": "diner",
        "bon_pour_diabete": True,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": True,
        "conseil_diabete": "Excellent choix. Léger, hydratant et peu gras. Privilégier des poissons comme le bar ou le maquereau.",
        "conseil_hypertension": "Très recommandé. Léger et peu gras. Surveiller uniquement la quantité de sel ajoutée.",
        "conseil_obesite": "Très recommandé. Léger, hydratant et faible en graisses. Aucune restriction particulière.",
    },
    {
        "nom": "Koki",
        "image": "assets/images/koki.jpg",
        "categorie": "dejeuner",
        "bon_pour_diabete": True,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": False,
        "conseil_diabete": "Pas de problème particulier. Surveiller les accompagnements.",
        "conseil_hypertension": "Pas de problème particulier. Surveiller la quantité de sel.",
        "conseil_obesite": "L'huile de palme contenue dans le koki représente un apport en graisses important. Consommer avec modération.",
    },
    {
        "nom": "Spaghetti sautés",
        "image": "assets/images/spaghetti.jpg",
        "categorie": "tous",
        "bon_pour_diabete": False,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": False,
        "conseil_diabete": "Ni déconseillé ni conseillé. Consommer avec modération. Accompagner d'une sauce consistante avec beaucoup de légumes.",
        "conseil_hypertension": "Pas de restriction particulière. Éviter les excès de sel dans la sauce.",
        "conseil_obesite": "À consommer avec modération. Privilégier une sauce riche en légumes pour augmenter la satiété sans excès calorique.",
    },
    {
        "nom": "Sanga",
        "image": "assets/images/sanga.jpg",
        "categorie": "dejeuner",
        "bon_pour_diabete": False,
        "bon_pour_hypertension": False,
        "bon_pour_obesite": False,
        "conseil_diabete": "Déconseillé en raison de la teneur élevée en glucose du maïs et des noix. Remplacer par des légumes sautés avec du plantain bouilli.",
        "conseil_hypertension": "Peut être consommé mais doit être surveillé. Limiter la quantité et les assaisonnements.",
        "conseil_obesite": "Déconseillé. Remplacer par des légumes sautés avec du plantain mûr ou non mûr bouilli.",
    },
    {
        "nom": "Riz",
        "image": "assets/images/riz.jpg",
        "categorie": "tous",
        "bon_pour_diabete": False,
        "bon_pour_hypertension": True,
        "bon_pour_obesite": False,
        "conseil_diabete": "Déconseillé car le riz est plus sucré que les spaghettis. Préférer le riz complet comme alternative.",
        "conseil_hypertension": "Aucun problème particulier. Surveiller la teneur en sel de l'accompagnement.",
        "conseil_obesite": "À éviter si la personne est sédentaire. Le riz complet peut être une meilleure alternative.",
    },
    {
        "nom": "Beignets haricot",
        "image": "assets/images/beignets_haricot.jpg",
        "categorie": "petit_dejeuner",
        "bon_pour_diabete": False,
        "bon_pour_hypertension": False,
        "bon_pour_obesite": False,
        "conseil_diabete": "Les haricots sont acceptables mais éviter la friture avec du sucre blanc. Remplacer par du plantain bouilli comme accompagnement.",
        "conseil_hypertension": "Préparer avec peu d'huile et éviter les mauvaises huiles de friture.",
        "conseil_obesite": "Éviter la friture excessive. Utiliser le minimum d'huile possible et préférer une huile de qualité.",
    },
]


def run():
    created_count = 0
    updated_count = 0

    for plat in plats:
        obj, created = RecetteLocale.objects.update_or_create(
            nom=plat["nom"],
            defaults={
                "image": plat["image"],
                "categorie": plat["categorie"],
                "bon_pour_diabete": plat["bon_pour_diabete"],
                "bon_pour_hypertension": plat["bon_pour_hypertension"],
                "bon_pour_obesite": plat["bon_pour_obesite"],
                "conseil_diabete": plat["conseil_diabete"],
                "conseil_hypertension": plat["conseil_hypertension"],
                "conseil_obesite": plat["conseil_obesite"],
            },
        )
        if created:
            created_count += 1
            print(f"[CRÉÉ]   id={obj.id:<3} {obj.nom}")
        else:
            updated_count += 1
            print(f"[MAJ]    id={obj.id:<3} {obj.nom}")

    print("\n--- Résumé ---")
    print(f"Créés      : {created_count}")
    print(f"Mis à jour : {updated_count}")
    print(f"Total en base : {RecetteLocale.objects.count()}")
    print("\n--- Liste complète ---")
    for r in RecetteLocale.objects.all().order_by("id"):
        print(f"id={r.id:<3} -> {r.nom}")


run()