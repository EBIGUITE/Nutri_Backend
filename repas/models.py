from django.db import models
from django.conf import settings
from aliments.models import RecetteLocale


class Journee(models.Model):
    """
    Journée alimentaire complète avec 4 moments
    Modèle principal pour le suivi nutritionnel
    """
    VERDICT_CHOICES = [
        ('equilibre', 'Équilibré'),
        ('a_surveiller', 'À surveiller'),
        ('deconseille', 'Déconseillé'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='journees'
    )
    date = models.DateField(
        db_index=True,
        help_text="Journée au format YYYY-MM-DD"
    )
    
    # Verdict global cumulatif
    verdict_global = models.CharField(
        max_length=20,
        choices=VERDICT_CHOICES,
        blank=True,
        default=''
    )
    analyse_global = models.TextField(
        blank=True,
        help_text="Résumé de l'analyse IA pour la journée"
    )
    suggestions = models.JSONField(
        default=list,
        blank=True,
        help_text="Suggestions d'ajustement pour la journée"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date']
        unique_together = ('user', 'date')
    
    def __str__(self):
        return f"Journée {self.user.nom} - {self.date}"
    
    def serialize(self):
        return {
            "id": self.id,
            "date": str(self.date),
            "verdict_global": self.verdict_global,
            "analyse_global": self.analyse_global,
            "suggestions": self.suggestions,
            "moments": [m.serialize() for m in self.moments.all()],
            "created_at": str(self.created_at),
        }


class MomentRepas(models.Model):
    """
    Un moment de la journée avec ses plats sélectionnés
    (petit déjeuner, déjeuner, collation, dîner)
    """
    MOMENT_CHOICES = [
        ('petit_dejeuner', 'Petit déjeuner'),
        ('dejeuner', 'Déjeuner'),
        ('collation', 'Collation'),
        ('diner', 'Dîner'),
    ]
    
    VERDICT_CHOICES = [
        ('recommande', 'Recommandé'),
        ('a_surveiller', 'À surveiller'),
        ('deconseille', 'Déconseillé'),
    ]
    
    journee = models.ForeignKey(
        Journee,
        on_delete=models.CASCADE,
        related_name='moments'
    )
    moment = models.CharField(
        max_length=20,
        choices=MOMENT_CHOICES
    )
    
    # Verdict du moment
    verdict = models.CharField(
        max_length=20,
        choices=VERDICT_CHOICES,
        default='recommande'
    )
    analyse = models.TextField(
        blank=True,
        help_text="Analyse IA du moment"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['journee', 'moment']
        unique_together = ('journee', 'moment')
    
    def __str__(self):
        return f"{self.journee.user.nom} - {self.get_moment_display()} ({self.journee.date})"
    
    def serialize(self):
        return {
            "id": self.id,
            "moment": self.moment,
            "moment_display": self.get_moment_display(),
            "verdict": self.verdict,
            "analyse": self.analyse,
            "recettes": [r.serialize() for r in self.recettes_analysees.all()],
        }


class MomentRepasRecette(models.Model):
    """
    Lien entre un moment et une recette avec analyse personnalisée
    """
    VERDICT_CHOICES = [
        ('recommande', 'Recommandé'),
        ('a_surveiller', 'À surveiller'),
        ('deconseille', 'Déconseillé'),
    ]
    
    moment = models.ForeignKey(
        MomentRepas,
        on_delete=models.CASCADE,
        related_name='recettes_analysees'
    )
    recette = models.ForeignKey(
        RecetteLocale,
        on_delete=models.CASCADE,
        related_name='moments'
    )
    
    # Verdict spécifique pour cette recette + patient
    verdict = models.CharField(
        max_length=20,
        choices=VERDICT_CHOICES,
        default='recommande'
    )
    raisons = models.JSONField(
        default=list,
        blank=True,
        help_text="Raisons du verdict (liste)"
    )
    conseils = models.JSONField(
        default=list,
        blank=True,
        help_text="Conseils pratiques (liste)"
    )
    alternatives = models.ManyToManyField(
        RecetteLocale,
        related_name='+',
        blank=True,
        help_text="Recettes alternatives recommandées"
    )
    
    # Analyse complète générée par l'IA
    analyse_complete = models.JSONField(
        default=dict,
        blank=True,
        help_text="Réponse complète de l'IA en JSON"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['moment', 'recette']
        unique_together = ('moment', 'recette')
    
    def __str__(self):
        return f"{self.recette.nom} ({self.verdict}) - {self.moment.journee.date}"
    
    def serialize(self):
        return {
            "id": self.id,
            "recette": self.recette.serialize(),
            "verdict": self.verdict,
            "raisons": self.raisons,
            "conseils": self.conseils,
            "alternatives": [alt.serialize() for alt in self.alternatives.all()],
            "analyse_complete": self.analyse_complete,
        }
    
class ConseilJour(models.Model):
    """
    Cache journalier des conseils générés par l'IA pour la page d'accueil :
    repas recommandés + aliments à surveiller, selon la pathologie du patient.
    Un seul enregistrement par (user, date).
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conseils_jour'
    )
    date = models.DateField(db_index=True)

    repas_recommandes = models.JSONField(
        default=list,
        blank=True,
        help_text="Liste de dicts {nom, image} générés par l'IA"
    )
    aliments_a_surveiller = models.JSONField(
        default=list,
        blank=True,
        help_text="Liste de noms de plats à éviter, générés par l'IA"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"Conseils {self.user.nom} - {self.date}"

    def serialize(self):
        return {
            "date": str(self.date),
            "repas_recommandes": self.repas_recommandes,
            "aliments_a_surveiller": self.aliments_a_surveiller,
        }
