from django.db import models
from django.conf import settings
from repas.models import Repas


class SuiviNutritionnel(models.Model):

    user               = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='suivis')
    repas              = models.ForeignKey(Repas, on_delete=models.CASCADE, related_name='suivis')
    date               = models.DateField(auto_now_add=True)
    total_calories     = models.FloatField(default=0)
    #objectif_calorique = models.FloatField(default=2000)
    #objectif_atteint   = models.BooleanField(default=False)

   # def verifier_objectif(self):
       # self.objectif_atteint = self.total_calories >= self.objectif_calorique
        #self.save()

    def __str__(self):
        return f"Suivi {self.user.prenom} - {self.date}"

    def serialize(self):
        return {
            "id":                  self.id,
            "date":                str(self.date),
            "repas":               self.repas.serialize(),
            "total_calories":      self.total_calories,
            #"objectif_calorique":  self.objectif_calorique,
            #"objectif_atteint":    self.objectif_atteint,
        }


class RepasHistory(models.Model):

    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='historique')
    repas       = models.ForeignKey(Repas, on_delete=models.CASCADE, related_name='historique')
    consulte_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-consulte_le']

    def __str__(self):
        return f"Historique {self.user.prenom} - {self.repas.nom}"

    def serialize(self):
        return {
            "id": self.id,
            "consulte_le": str(self.consulte_le),
            "repas": {
                "id": self.repas.id,
                "nom": self.repas.nom,
                "total_calories": self.repas.total_calories,
                "notes": self.repas.notes,
                "date": str(self.repas.date),
                "composants":     [c.serialize() for c in self.repas.composants.all()],
            },
             "patient": {
                "id":     self.user.id,
                "nom":    self.user.nom,
                "prenom": self.user.prenom,
                "email":  self.user.email,
            }

        }
