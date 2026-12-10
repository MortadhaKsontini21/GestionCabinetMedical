from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import Appointment, Status


# ---------------------------------------------------------------------------
# Filtre personnalisé sur la date du rendez-vous (SimpleListFilter)
# ---------------------------------------------------------------------------

class DateRangeFilter(admin.SimpleListFilter):
    title = 'date du rendez-vous'
    parameter_name = 'daterange'

    def lookups(self, request, model_admin):
        return (
            ('today', "Aujourd'hui"),
            ('week', 'Cette semaine'),
            ('upcoming', 'À venir'),
        )

    def queryset(self, request, queryset):
        value = self.value()
        today = timezone.localdate()
        if value == 'today':
            return queryset.filter(appointment_date__date=today)
        if value == 'week':
            start_of_week = today - timedelta(days=today.weekday())  # lundi
            end_of_week = start_of_week + timedelta(days=6)           # dimanche
            return queryset.filter(
                appointment_date__date__gte=start_of_week,
                appointment_date__date__lte=end_of_week,
            )
        if value == 'upcoming':
            return queryset.filter(appointment_date__gte=timezone.now())


# ---------------------------------------------------------------------------
# Inline : historique des rendez-vous dans la fiche du patient
# ---------------------------------------------------------------------------

class AppointmentInline(admin.StackedInline):
    model = Appointment
    extra = 0
    show_change_link = True
    fields = ('appointment_date', 'status', 'duration_minutes', 'reason')
    readonly_fields = ('appointment_date', 'status', 'duration_minutes', 'reason')


# ---------------------------------------------------------------------------
# Actions en masse
# ---------------------------------------------------------------------------

@admin.action(description='Confirmer les rendez-vous sélectionnés')
def confirm_appointments(modeladmin, request, queryset):
    # update() ne passe ni par save() ni par clean() : c'est suffisant pour
    # changer le statut, y compris sur un rendez-vous déjà passé.
    queryset.update(status=Status.CONFIRMED)


@admin.action(description='Annuler les rendez-vous sélectionnés')
def cancel_appointments(modeladmin, request, queryset):
    queryset.update(status=Status.CANCELLED)


# ---------------------------------------------------------------------------
# ModelAdmin d'Appointment
# ---------------------------------------------------------------------------

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('appointment_date', 'doctor', 'patient',
                    'duration_minutes', 'status')
    list_filter = ('status', 'doctor', DateRangeFilter)
    search_fields = (
        'patient__last_name',
        'patient__first_name',
        'patient__national_id',
        'doctor__last_name',
        'doctor__first_name',
        'doctor__license_number',
        'reason',
    )
    ordering = ('-appointment_date',)
    actions = [confirm_appointments, cancel_appointments]
    autocomplete_fields = ('doctor', 'patient')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20
    date_hierarchy = 'appointment_date'

    fieldsets = (
        ('Participants', {'fields': ('doctor', 'patient')}),
        ('Planification', {'fields': ('appointment_date', 'duration_minutes', 'status')}),
        ('Dossier', {'fields': ('reason', 'prescription')}),
        ('Suivi', {'fields': ('created_at', 'updated_at')}),
    )
