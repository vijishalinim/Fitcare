from django.shortcuts import render, redirect, get_object_or_404
from .models import Patient,Doctor,Appointment
from .forms import PatientForm, DoctorForm, AppointmentForm
from .forms import PatientForm, DoctorForm, AppointmentForm, PatientBookingForm, PatientRegisterForm, DoctorRegisterForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required,user_passes_test

staff_required = user_passes_test(lambda u: u.is_staff, login_url='login')
@staff_required
def patient_list(request):
    patients = Patient.objects.all()
    return render(request, 'fitcare/patient_list.html', {'patients': patients})
@staff_required
def patient_add(request):
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('patient_list')
    else:
        form = PatientForm()
    return render(request, 'fitcare/patient_form.html', {'form': form})
@staff_required
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            return redirect('patient_list')
    else:
        form = PatientForm(instance=patient)
    return render(request, 'fitcare/patient_form.html', {'form': form})
@staff_required
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient.delete()
        return redirect('patient_list')
    return render(request, 'fitcare/patient_confirm_delete.html', {'patient': patient})
@login_required
def doctor_list(request):
    doctors = Doctor.objects.all()
    return render(request, 'fitcare/doctor_list.html', {'doctors': doctors})
@staff_required
def doctor_add(request):
    if request.method == 'POST':
        form = DoctorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('doctor_list')
    else:
        form = DoctorForm()
    return render(request, 'fitcare/doctor_form.html', {'form': form})
@staff_required
def appointment_list(request):
    appointments = Appointment.objects.select_related('patient', 'doctor')
    return render(request, 'fitcare/appointment_list.html', {'appointments': appointments})
@login_required
def appointment_add(request):
    patient = Patient.objects.filter(user=request.user).first()
    FormClass = PatientBookingForm if patient else AppointmentForm
    if request.method == 'POST':
        form = FormClass(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            if patient:
                appointment.patient = patient
            appointment.save()
            return redirect('home_redirect')
    else:
        form = FormClass()
    return render(request, 'fitcare/appointment_form.html', {'form': form})
def register_patient(request):
    if request.method == 'POST':
        form = PatientRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home_redirect')
    else:
        form = PatientRegisterForm()
    return render(request, 'fitcare/register.html', {'form': form, 'title': 'Patient Registration'})


def register_doctor(request):
    if request.method == 'POST':
        form = DoctorRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home_redirect')
    else:
        form = DoctorRegisterForm()
    return render(request, 'fitcare/register.html', {'form': form, 'title': 'Doctor Registration'})
@login_required
def doctor_dashboard(request):
    doctor = Doctor.objects.filter(user=request.user).first()
    if doctor is None:
        # logged in, but not a doctor (for example a patient)
        return redirect('patient_list')
    appointments = Appointment.objects.filter(doctor=doctor).order_by('date', 'time')
    return render(request, 'fitcare/doctor_dashboard.html', {
        'doctor': doctor,
        'appointments': appointments,
    })
@login_required
def appointment_complete(request, pk):
    doctor = Doctor.objects.filter(user=request.user).first()
    appointment = get_object_or_404(Appointment, pk=pk, doctor=doctor)
    if request.method == 'POST':
        appointment.status = 'completed'
        appointment.save()
    return redirect('doctor_dashboard')
@login_required
def patient_dashboard(request):
    patient = Patient.objects.filter(user=request.user).first()
    if patient is None:
        # logged in, but not a patient (for example a doctor)
        return redirect('doctor_dashboard')
    appointments = Appointment.objects.filter(patient=patient).order_by('-date', '-time')
    return render(request, 'fitcare/patient_dashboard.html', {
        'patient': patient,
        'appointments': appointments,
    })
@login_required
def home_redirect(request):
    if Doctor.objects.filter(user=request.user).exists():
        return redirect('doctor_dashboard')
    if Patient.objects.filter(user=request.user).exists():
        return redirect('patient_dashboard')
    return redirect('patient_list')
def home(request):
    if request.user.is_authenticated:
        return redirect('home_redirect')
    return render(request, 'fitcare/home.html')