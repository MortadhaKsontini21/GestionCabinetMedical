from django import forms

from .models import Doctor, Patient, Specialty


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['username', 'first_name', 'last_name', 'email',
                  'license_number', 'phone', 'specialties']

    def save(self, commit=True):
        doctor = super().save(commit=False)
        # Mot de passe par défaut réutilisable pour la démo (à changer ensuite).
        if not doctor.password:
            doctor.set_password('!DocPass123')
        if commit:
            doctor.save()
            self.save_m2m()
        return doctor


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['username', 'first_name', 'last_name', 'email',
                  'national_id', 'phone', 'birth_date']


class SpecialtyForm(forms.ModelForm):
    class Meta:
        model = Specialty
        fields = ['name']
