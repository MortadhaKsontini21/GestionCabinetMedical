from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Status(models.TextChoices):
    PENDING = 'PENDING', 'En attente'
    CONFIRMED = 'CONFIRMED', 'Confirmé'
    CANCELLED = 'CANCELLED', 'Annulé'


class Appointment(models.Model):
    """
    Entité associative autonome reliant Doctor et Patient.
    Deux clés étrangères distinctes (doctor, patient) : le même couple
    médecin-patient peut avoir plusieurs rendez-vous → ni ManyToManyField
    ni classe through.
    """
    doctor = models.ForeignKey(
        'AccountApp.Doctor',
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name="Médecin",
    )
    patient = models.ForeignKey(
        'AccountApp.Patient',
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name="Patient",
    )
    appointment_date = models.DateTimeField(verbose_name="Date et heure du rendez-vous")
    reason = models.TextField(verbose_name="Motif")
    prescription = models.FileField(
        upload_to='prescriptions/',
        blank=True,
        validators=[FileExtensionValidator(['pdf'])],
        verbose_name="Ordonnance",
        help_text="Fichier PDF uniquement, déposé par le médecin après la consultation.",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Statut",
    )
    duration_minutes = models.PositiveIntegerField(default=30, verbose_name="Durée (minutes)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"
        ordering = ['appointment_date']
        constraints = [
            # Un même médecin ne peut pas avoir deux rendez-vous à la même date/heure.
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_doctor_appointment_date',
            ),
        ]

    def clean(self):
        """
        appointment_date doit être postérieure à maintenant, à la création
        ou lorsque la date est modifiée. Un rendez-vous passé reste modifiable
        (ex. ajout de l'ordonnance) : on ne rejette que si la date change
        vers une valeur passée.
        """
        from datetime import timedelta

        if self.pk:
            try:
                original = Appointment.objects.get(pk=self.pk)
            except Appointment.DoesNotExist:
                original = None
            if original is not None and original.appointment_date == self.appointment_date:
                # Date inchangée : modification d'un rendez-vous existant (ex. ordonnance).
                return

        if self.appointment_date is not None and self.appointment_date <= timezone.now():
            raise ValidationError(
                {'appointment_date': "La date du rendez-vous doit être postérieure à la date et à l'heure actuelles."}
            )

    def __str__(self):
        return (f"{self.patient.last_name} {self.patient.first_name} avec "
                f"Dr. {self.doctor.last_name} – {self.appointment_date:%d/%m/%Y %H:%M}")
