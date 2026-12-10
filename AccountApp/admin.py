from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from AppointmentApp.admin import AppointmentInline

from .models import Doctor, Patient, Specialty, User


# ---------------------------------------------------------------------------
# 3.1 – Specialty
# ---------------------------------------------------------------------------

@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)


# ---------------------------------------------------------------------------
# 3.4 – User (CustomUserAdmin) : mot de passe toujours haché
# ---------------------------------------------------------------------------

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    Hérite de UserAdmin pour conserver la gestion sécurisée du mot de passe.
    add_fieldsets est enrichi pour recueillir prénom, nom et e-mail à la
    création. Il n'est utilisé que pour ce modèle (pas pour Doctor/Patient).
    """
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations personnelles', {
            'fields': ('first_name', 'last_name', 'email'),
        }),
    )


# ---------------------------------------------------------------------------
# 3.2 – Doctor
# ---------------------------------------------------------------------------

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'license_number', 'phone')
    list_filter = ('specialties',)
    search_fields = ('license_number', 'last_name', 'first_name')
    ordering = ('last_name',)
    filter_horizontal = ('specialties',)
    list_per_page = 20

    fieldsets = (
        ('Compte', {
            'fields': ('username', 'email'),
            'description': 'Identifiants de connexion. '
                           'Pour modifier le mot de passe, utiliser '
                           '<a href="../password/">ce formulaire</a>.',
        }),
        ('Médecin', {
            'fields': ('last_name', 'first_name', 'license_number',
                       'phone', 'specialties'),
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        # license_number non modifiable après la création
        if obj:
            return self.readonly_fields + ('license_number',)
        return self.readonly_fields


# ---------------------------------------------------------------------------
# 3.3 / 3.5 – Patient (avec AppointmentInline)
# ---------------------------------------------------------------------------

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'national_id', 'phone', 'birth_date')
    search_fields = ('last_name', 'first_name', 'national_id')
    ordering = ('last_name',)
    list_per_page = 20
    inlines = [AppointmentInline]

    fieldsets = (
        ('Compte', {
            'fields': ('username', 'email'),
            'description': 'Identifiants de connexion. '
                           'Pour modifier le mot de passe, utiliser '
                           '<a href="../password/">ce formulaire</a>.',
        }),
        ('Patient', {
            'fields': ('last_name', 'first_name', 'national_id',
                       'phone', 'birth_date'),
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        # national_id non modifiable après la création
        if obj:
            return self.readonly_fields + ('national_id',)
        return self.readonly_fields
