from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect

from AppointmentApp.models import Appointment

from .forms import DoctorForm, PatientForm, SpecialtyForm
from .models import Doctor, Patient, Specialty


# ---------------------------------------------------------------------------
# Médecins
# ---------------------------------------------------------------------------

@login_required
def doctor_list(request):
    doctors = Doctor.objects.all().prefetch_related('specialties')
    return render(request, 'AccountApp/doctor_list.html', {'doctors': doctors})


@login_required
def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    appointments = Appointment.objects.filter(doctor=doctor)
    return render(request, 'AccountApp/doctor_detail.html',
                  {'doctor': doctor, 'appointments': appointments})


@login_required
def doctor_create(request):
    form = DoctorForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        doctor = form.save()
        messages.success(request, f'Médecin {doctor.last_name} ajouté avec succès.')
        return redirect('doctor_detail', pk=doctor.pk)
    return render(request, 'AccountApp/doctor_form.html',
                  {'form': form, 'title': 'Ajouter un médecin'})


@login_required
def doctor_update(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    form = DoctorForm(request.POST or None, instance=doctor)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Médecin modifié avec succès.')
        return redirect('doctor_detail', pk=doctor.pk)
    return render(request, 'AccountApp/doctor_form.html',
                  {'form': form, 'title': f'Modifier {doctor}'})


@login_required
def doctor_delete(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        name = str(doctor)
        doctor.delete()
        messages.success(request, f'Médecin {name} supprimé.')
        return redirect('doctor_list')
    return render(request, 'confirm_delete.html',
                  {'object': doctor, 'type': 'médecin',
                   'cancel_url': 'doctor_detail', 'pk': pk})


# ---------------------------------------------------------------------------
# Patients
# ---------------------------------------------------------------------------

@login_required
def patient_list(request):
    patients = Patient.objects.all()
    return render(request, 'AccountApp/patient_list.html', {'patients': patients})


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    appointments = Appointment.objects.filter(patient=patient)
    return render(request, 'AccountApp/patient_detail.html',
                  {'patient': patient, 'appointments': appointments})


@login_required
def patient_create(request):
    form = PatientForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        patient = form.save(commit=False)
        patient.set_password('!PatPass123')
        patient.save()
        messages.success(request, f'Patient {patient.last_name} ajouté avec succès.')
        return redirect('patient_detail', pk=patient.pk)
    return render(request, 'AccountApp/patient_form.html',
                  {'form': form, 'title': 'Ajouter un patient'})


@login_required
def patient_update(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    form = PatientForm(request.POST or None, instance=patient)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Patient modifié avec succès.')
        return redirect('patient_detail', pk=patient.pk)
    return render(request, 'AccountApp/patient_form.html',
                  {'form': form, 'title': f'Modifier {patient}'})


@login_required
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        name = str(patient)
        patient.delete()
        messages.success(request, f'Patient {name} supprimé.')
        return redirect('patient_list')
    return render(request, 'confirm_delete.html',
                  {'object': patient, 'type': 'patient',
                   'cancel_url': 'patient_detail', 'pk': pk})


# ---------------------------------------------------------------------------
# Spécialités
# ---------------------------------------------------------------------------

def specialty_list(request):
    specialties = Specialty.objects.all().prefetch_related('doctor_set')
    return render(request, 'AccountApp/specialty_list.html',
                  {'specialties': specialties})


@login_required
def specialty_create(request):
    form = SpecialtyForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        specialty = form.save()
        messages.success(request, f'Spécialité « {specialty.name} » ajoutée.')
        return redirect('specialty_list')
    return render(request, 'AccountApp/specialty_form.html',
                  {'form': form, 'title': 'Ajouter une spécialité'})


@login_required
def specialty_update(request, pk):
    specialty = get_object_or_404(Specialty, pk=pk)
    form = SpecialtyForm(request.POST or None, instance=specialty)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Spécialité modifiée.')
        return redirect('specialty_list')
    return render(request, 'AccountApp/specialty_form.html',
                  {'form': form, 'title': f'Modifier {specialty.name}'})


@login_required
def specialty_delete(request, pk):
    specialty = get_object_or_404(Specialty, pk=pk)
    if request.method == 'POST':
        specialty.delete()
        messages.success(request, f'Spécialité « {specialty.name} » supprimée.')
        return redirect('specialty_list')
    return render(request, 'confirm_delete.html',
                  {'object': specialty, 'type': 'spécialité',
                   'cancel_url': 'specialty_list', 'pk': pk})
