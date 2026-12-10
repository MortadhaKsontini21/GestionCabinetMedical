from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models
from django.utils import timezone


# ---------------------------------------------------------------------------
# Validator personnalisé : la date doit être antérieure à aujourd'hui
# ---------------------------------------------------------------------------

def validate_past_date(value):
    """Lève une ValidationError si la date n'est pas antérieure à la date du jour."""
    from django.core.exceptions import ValidationError
    if value >= timezone.localdate():
        raise ValidationError(
            "La date de naissance doit être antérieure à la date du jour."
        )


# ---------------------------------------------------------------------------
# Modèle User – point d'extension du projet
# ---------------------------------------------------------------------------

class User(AbstractUser):
    """
    Modèle utilisateur personnalisé.
    Hérite de AbstractUser sans champ supplémentaire.
    AUTH_USER_MODEL = 'AccountApp.User' dans settings.py.
    """
    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"


# ---------------------------------------------------------------------------
# Specialty – liste ouverte de spécialités médicales
# ---------------------------------------------------------------------------

class Specialty(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Spécialité")

    class Meta:
        verbose_name = "Spécialité"
        verbose_name_plural = "Spécialités"
        ordering = ['name']

    def __str__(self):
        return self.name


# ---------------------------------------------------------------------------
# Doctor – hérite de User (héritage multi-tables)
# ---------------------------------------------------------------------------

class Doctor(User):
    """
    Médecin. Hérite de User via héritage multi-tables (user_ptr).
    first_name / last_name / email viennent de AbstractUser → ne pas les redéclarer.
    """
    license_number = models.CharField(
        max_length=6,
        unique=True,
        validators=[MinLengthValidator(6)],
        verbose_name="Numéro d'inscription à l'ordre",
        help_text="Exactement 6 caractères.",
    )
    phone = models.CharField(
        max_length=8,
        blank=True, null=True,
        validators=[RegexValidator(r'^\d{8}$', "Le numéro de téléphone doit contenir exactement 8 chiffres.")],
        verbose_name="Téléphone",
        help_text="Exactement 8 chiffres.",
    )
    specialties = models.ManyToManyField(
        Specialty,
        blank=True,
        verbose_name="Spécialités",
    )

    class Meta:
        verbose_name = "Médecin"
        verbose_name_plural = "Médecins"

    def __str__(self):
        return f"Dr. {self.last_name} {self.first_name} ({self.license_number})"


# ---------------------------------------------------------------------------
# Patient – hérite de User (héritage multi-tables)
# ---------------------------------------------------------------------------

class Patient(User):
    """
    Patient. Hérite de User via héritage multi-tables (user_ptr).
    first_name / last_name correspondent au prénom et au nom du patient.
    """
    national_id = models.CharField(
        max_length=8,
        unique=True,
        validators=[RegexValidator(r'^\d{8}$', "Le CIN doit contenir exactement 8 chiffres.")],
        verbose_name="Numéro CIN",
        help_text="Exactement 8 chiffres.",
    )
    phone = models.CharField(
        max_length=8,
        validators=[RegexValidator(r'^\d{8}$', "Le numéro de téléphone doit contenir exactement 8 chiffres.")],
        verbose_name="Téléphone",
        help_text="Exactement 8 chiffres.",
    )
    birth_date = models.DateField(
        validators=[validate_past_date],
        verbose_name="Date de naissance",
    )

    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"

    def __str__(self):
        return f"{self.last_name} {self.first_name} (CIN : {self.national_id})"
