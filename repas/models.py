from django.db import models
from django.conf import settings


class Repas(models.Model):

    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='repas')
    nom  = models.CharField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='repas/', null=True, blank=True)
    total_calories = models.FloatField(default=0)
    notes = models.TextField(blank=True)

    def calculer_calories(self):
        total = sum(c.calories for c in self.composants.all())
        self.total_calories = total
        self.save()
        return total

    def __str__(self):
        return f"{self.nom} - {self.user.prenom} ({self.date.date()})"

    def serialize(self):
        return {
            "id":             self.id,
            "nom":            self.nom,
            "date":           str(self.date),
            "total_calories": self.total_calories,
            "notes":          self.notes,
            "image":          self.image.url if self.image else None,
            "composants":     [c.serialize() for c in self.composants.all()],
        }


class RepasComponent(models.Model):

    repas     = models.ForeignKey(Repas, on_delete=models.CASCADE, related_name='composants')
    nom       = models.CharField(max_length=200)
    quantite  = models.FloatField(help_text="En grammes")
    calories  = models.FloatField(default=0)
    proteines = models.FloatField(default=0)
    glucides  = models.FloatField(default=0)
    lipides   = models.FloatField(default=0)

    def __str__(self):
        return f"{self.nom} ({self.quantite}g)"

    def serialize(self):
        return {
            "id":        self.id,
            "nom":       self.nom,
            "quantite":  self.quantite,
            "calories":  self.calories,
            "proteines": self.proteines,
            "glucides":  self.glucides,
            "lipides":   self.lipides,
        }
