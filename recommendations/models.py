from django.db import models
from django.conf import settings


class Recommendation(models.Model):

    TYPE_CHOICES = [
        ('conseil', 'Conseil'),
        ('alerte',  'Alerte'),
    ]

    SOURCE_CHOICES = [
        ('ia',      'Assistant IA'),
        ('medecin', 'Médecin'),
    ]

    user    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recommandations')
    message = models.TextField()
    date    = models.DateTimeField(auto_now_add=True)
    type    = models.CharField(max_length=10, choices=TYPE_CHOICES, default='conseil')
    source  = models.CharField(max_length=10, choices=SOURCE_CHOICES, default='ia')

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"[{self.type}] {self.user.prenom} - {self.date.date()}"

    def serialize(self):
        return {
            "id":      self.id,
            "message": self.message,
            "date": str(self.date),
            "type": self.type,
            "source": self.source,
        }
