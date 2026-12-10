from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect

from .forms import AppointmentForm
from .models import Appointment, Status


@login_required
def appointment_list(request):
    appointments = Appointment.objects.select_related('doctor', 'patient').all()
    status_filter = request.GET.get('status')
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    return render(request, 'AppointmentApp/appointment_list.html',
                  {'appointments': appointments, 'Status': Status,
                   'status_filter': status_filter})


@login_required
def appointment_detail(request, pk):
    appointment = get_object_or_404(
        Appointment.objects.select_related('doctor', 'patient'), pk=pk)
    return render(request, 'AppointmentApp/appointment_detail.html',
                  {'appointment': appointment})


@login_required
def appointment_create(request):
    form = AppointmentForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        appointment = form.save()
        messages.success(request, 'Rendez-vous créé avec succès.')
        return redirect('appointment_detail', pk=appointment.pk)
    return render(request, 'AppointmentApp/appointment_form.html',
                  {'form': form, 'title': 'Prendre un rendez-vous'})


@login_required
def appointment_update(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    form = AppointmentForm(request.POST or None, request.FILES or None,
                          instance=appointment)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Rendez-vous modifié avec succès.')
        return redirect('appointment_detail', pk=appointment.pk)
    return render(request, 'AppointmentApp/appointment_form.html',
                  {'form': form, 'title': 'Modifier le rendez-vous'})


@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Rendez-vous supprimé.')
        return redirect('appointment_list')
    return render(request, 'confirm_delete.html',
                  {'object': appointment, 'type': 'rendez-vous',
                   'cancel_url': 'appointment_detail', 'pk': pk})
