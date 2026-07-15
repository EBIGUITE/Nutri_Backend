from django.db import models
from django.conf import settings
from repas.models import Journee


class JourneeHistory(models.Model):
    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='historique')
    journee     = models.ForeignKey(Journee, on_delete=models.CASCADE, related_name='historique')
    consulte_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-consulte_le']

    def __str__(self):
        return f"Historique {self.user.nom} - Journée {self.journee.date}"

    def serialize(self):
        return {
            "id": self.id,
            "consulte_le": str(self.consulte_le),
            "journee": self.journee.serialize(),
            "patient": {
                "id":     self.user.id,
                "nom":    self.user.nom,
                "email":  self.user.email,
            }
        }
