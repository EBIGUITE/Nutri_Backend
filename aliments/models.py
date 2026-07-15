from django.db import models


class Ingredient(models.Model):
    """
    Ingrédient de base avec valeurs nutritionnelles pour 100g
    """
    nom            = models.CharField(max_length=200)
    #nom_alternatif = models.CharField(max_length=200, blank=True)
    #visible = models.BooleanField(default=True)

    class Meta:
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def serialize(self):
        return {
            "id":        self.id,
            "nom":       self.nom,
        }


class RecetteLocale(models.Model):
    """
    Recette complète d'un plat local camerounais
    """
    CATEGORIE_CHOICES = [
        ('petit déjeuner', 'Petit déjeuner'),
        ('dîner',          'Dîner'),
        ('déjeuner', 'Déjeuner'),
        ('Collation',        'Collation'),
    ]

    nom                   = models.CharField(max_length=200)
    #nom_alternatif        = models.CharField(max_length=200, blank=True)
    categorie             = models.CharField(
                                max_length=20,
                                choices=CATEGORIE_CHOICES,
                            )
    #region                = models.CharField(max_length=200, blank=True)
    description           = models.TextField(blank=True)
    portion_standard      = models.FloatField(default=300, help_text="Portion standard en grammes")
    image                 = models.CharField(max_length=255, blank=True, null=True, help_text="Chemin de l'image (asset frontend)")
   

    # Recommandations médicales
    bon_pour_diabete      = models.BooleanField(default=True)
    bon_pour_hypertension = models.BooleanField(default=True)
    bon_pour_obesite      = models.BooleanField(default=True)
    #conseil_medical       = models.TextField(blank=True)
    conseil_diabete       = models.TextField(blank=True)
    conseil_hypertension  = models.TextField(blank=True)
    conseil_obesite       = models.TextField(blank=True)    
    # Recettes alternatives (pour les cas déconseillés)
    alternatives          = models.ManyToManyField(
                                'self',
                                symmetrical=False,
                                blank=True,
                                related_name='alternatives_de',
                                help_text="Recettes alternatives recommandées"
                            )
    created_at            = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nom']


    def __str__(self):
        return f"{self.nom} ({self.categorie})"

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
            "image":            self.image,
            
            "alternatives": [
                alt.id for alt in self.alternatives.all()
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

    def __str__(self):
        return f"{self.ingredient.nom}"

    