from django.db import models


class Ingredient(models.Model):
    """
    Ingrédient de base avec valeurs nutritionnelles pour 100g
    """
    nom            = models.CharField(max_length=200)
    #nom_alternatif = models.CharField(max_length=200, blank=True)
    calories       = models.FloatField(default=0)
    proteines      = models.FloatField(default=0)
    glucides       = models.FloatField(default=0)
    lipides        = models.FloatField(default=0)
    #fibres         = models.FloatField(default=0)

    class Meta:
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def serialize(self):
        return {
            "id":        self.id,
            "nom":       self.nom,
            "calories":  self.calories,
            "proteines": self.proteines,
            "glucides":  self.glucides,
            "lipides":   self.lipides,
            #"fibres":    self.fibres,
        }


class RecetteLocale(models.Model):
    """
    Recette complète d'un plat local camerounais
    """
    CATEGORIE_CHOICES = [
        ('petit déjeuner', 'Petit déjeuner'),
        ('dîner',          'Dîner'),
        ('souper',       'Souper'),
        ('déjeuner', 'Déjeuner'),
        ('boisson',        'Boisson'),
        ('dessert',        'Dessert'),
    ]

    nom                   = models.CharField(max_length=200)
    #nom_alternatif        = models.CharField(max_length=200, blank=True)
    categorie             = models.CharField(
                                max_length=20,
                                choices=CATEGORIE_CHOICES,
                            )
    #region                = models.CharField(max_length=200, blank=True)
    description           = models.TextField(blank=True)
    portion_standard      = models.FloatField(
                                default=300,
                                help_text="Portion standard en grammes"
                            )

    # Calculés automatiquement depuis les ingrédients
    calories_par_100g     = models.FloatField(default=0)
    proteines_par_100g    = models.FloatField(default=0)
    glucides_par_100g     = models.FloatField(default=0)
    lipides_par_100g      = models.FloatField(default=0)

    # Recommandations médicales
    bon_pour_diabete      = models.BooleanField(default=True)
    bon_pour_hypertension = models.BooleanField(default=True)
    bon_pour_obesite      = models.BooleanField(default=True)
    conseil_medical       = models.TextField(blank=True)
    conseil_diabete       = models.TextField(blank=True)
    conseil_hypertension  = models.TextField(blank=True)
    conseil_obesite       = models.TextField(blank=True)

    created_at            = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nom']

    def calculer_nutrition(self):
        """
        Calcule les valeurs nutritionnelles automatiquement
        depuis les ingrédients de la recette
        """
        total_poids    = 0
        total_calories = 0
        total_prot     = 0
        total_gluc     = 0
        total_lip      = 0

        for item in self.ingredients_recette.all():
            poids           = item.quantite_grammes
            facteur         = poids / 100
            total_poids    += poids
            total_calories += item.ingredient.calories  * facteur
            total_prot     += item.ingredient.proteines * facteur
            total_gluc     += item.ingredient.glucides  * facteur
            total_lip      += item.ingredient.lipides   * facteur

        if total_poids > 0:
            self.calories_par_100g  = round(total_calories / total_poids * 100, 1)
            self.proteines_par_100g = round(total_prot     / total_poids * 100, 1)
            self.glucides_par_100g  = round(total_gluc     / total_poids * 100, 1)
            self.lipides_par_100g   = round(total_lip      / total_poids * 100, 1)
            self.save()

    def __str__(self):
        return f"{self.nom} ({self.region})"

    def serialize(self, quantite=None):
        if quantite is None:
            quantite = self.portion_standard
        facteur = quantite / 100
        return {
            "id":               self.id,
            "nom":              self.nom,
           # "nom_alternatif":   self.nom_alternatif,
            "categorie":        self.categorie,
            #"region":           self.region,
            "description":      self.description,
            "portion_standard": self.portion_standard,
            "nutrition": {
                "calories":  round(self.calories_par_100g  * facteur, 1),
                "proteines": round(self.proteines_par_100g * facteur, 1),
                "glucides":  round(self.glucides_par_100g  * facteur, 1),
                "lipides":   round(self.lipides_par_100g   * facteur, 1),
            },
            "conseil_medical":       self.conseil_medical,
            "conseil_diabete":       self.conseil_diabete,
            "conseil_hypertension":  self.conseil_hypertension,
            "conseil_obesite":       self.conseil_obesite,
            "bon_pour_diabete":      self.bon_pour_diabete,
            "bon_pour_hypertension": self.bon_pour_hypertension,
            "bon_pour_obesite":      self.bon_pour_obesite,
            "ingredients": [
                i.serialize() for i in self.ingredients_recette.all()
            ],
        }


class IngredientRecette(models.Model):
    """
    Lien entre recette et ingrédients avec quantités
    """
    recette          = models.ForeignKey(
                           RecetteLocale,
                           on_delete=models.CASCADE,
                           related_name='ingredients_recette'
                       )
    ingredient       = models.ForeignKey(
                           Ingredient,
                           on_delete=models.CASCADE
                       )
    quantite_grammes = models.FloatField(
                           help_text="Quantité en grammes pour la recette"
                       )
    optionnel        = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.ingredient.nom} - {self.quantite_grammes}g"

    def serialize(self):
        facteur = self.quantite_grammes / 100
        return {
            "nom":              self.ingredient.nom,
            "quantite_grammes": self.quantite_grammes,
            "optionnel":        self.optionnel,
            "calories":         round(self.ingredient.calories  * facteur, 1),
            "proteines":        round(self.ingredient.proteines * facteur, 1),
            "glucides":         round(self.ingredient.glucides  * facteur, 1),
            "lipides":          round(self.ingredient.lipides   * facteur, 1),
        }