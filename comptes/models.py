from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin
)


# ─── Manager ──────────────────────────────────────────────
class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L'email est obligatoire")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        # ⚠️ On remplace set_password() par une assignation directe
        user.password = password  # mot de passe stocké en clair
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)

# ─── Patient ───────────────────────────────────────────────
class User(AbstractBaseUser, PermissionsMixin):

    GENDER_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]

    CONDITION_CHOICES = [
        ('diabete',     'Diabète'),
        ('hypertension', 'Hypertension'),
        ('obesite',      'Obésité'),
        ('none',         'Aucune'),
    ]

    # ── Champs ──
    email      = models.EmailField(unique=True)
    password   = models.CharField(max_length=200)
    nom        = models.CharField(max_length=100)
    prenom     = models.CharField(max_length=100)
    age        = models.PositiveIntegerField(null=True, blank=True)
    taille     = models.FloatField(null=True, blank=True, help_text="En cm")
    poids      = models.FloatField(null=True, blank=True, help_text="En kg")
    genre      = models.CharField(
                     max_length=1,
                     choices=GENDER_CHOICES,
                     blank=True
                 )
    pathologie = models.CharField(
                     max_length=20,
                     choices=CONDITION_CHOICES,
                     default='none'
                 )
    description     = models.TextField(blank=True)
    allergies       = models.TextField(
                          blank=True,
                          help_text="Allergies séparées par des virgules"
                      )
    profile_picture = models.ImageField(
                          upload_to='profiles/',
                          null=True,
                          blank=True
                      )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active  = models.BooleanField(default=True)
    is_staff   = models.BooleanField(default=False)  # ← manquait

    objects = UserManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.email})"

    def serialize(self):
        return {
            "id":         self.id,
            "email":      self.email,
            "nom":        self.nom,
            "prenom":     self.prenom,
            "age":        self.age,
            "taille":     self.taille,
            "poids":      self.poids,
            "genre":      self.genre,
            "pathologie": self.pathologie,
            "allergies":  self.allergies,
        }


#Médecin 
class Doctor(models.Model):

    

    nom        = models.CharField(max_length=100)
    prenom     = models.CharField(max_length=100)
    email      = models.EmailField(unique=True)
    password   = models.CharField(max_length=200)
    
    # Un médecin suit plusieurs patients
    # Un patient peut avoir plusieurs médecins
    patients = models.ManyToManyField(
        User,
        related_name='doctors',
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dr. {self.prenom} {self.nom}"

    def serialize(self):
        return {
            "id":        self.id,
            "nom":       self.nom,
            "prenom":    self.prenom,
            "email":     self.email,
        }