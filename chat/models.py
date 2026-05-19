from django.db import models
from django.conf import settings


class ChatMessage(models.Model):

    ROLE_CHOICES = [
        ('user',      'Utilisateur'),
        ('assistant', 'Assistant IA'),
    ]

    user       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='messages')
    role       = models.CharField(max_length=10, choices=ROLE_CHOICES)
    contenu    = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.role}] {self.user.prenom} - {self.created_at}"

    def serialize(self):
        return {
            "id":         self.id,
            "role":       self.role,
            "contenu":    self.contenu,
            "created_at": str(self.created_at),
        }
