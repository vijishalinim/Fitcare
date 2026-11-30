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
    if not patient and not request.user.is_staff:
        return redirect('home_redirect')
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
        initial = {}
        doctor_id = request.GET.get('doctor', '')
        if doctor_id.isdigit():
            initial['doctor'] = int(doctor_id)
        form = FormClass(initial=initial)
    return render(request, 'fitcare/appointment_form.html', {'form': form})
def register_patient(request):
    if request.method == 'POST':
        form = PatientRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('home_redirect')
    else:
        form = PatientRegisterForm()
    return render(request, 'fitcare/register.html', {'form': form, 'title': 'Patient Registration'})


def register_doctor(request):
    if request.method == 'POST':
        form = DoctorRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('home_redirect')
    else:
        form = DoctorRegisterForm()
    return render(request, 'fitcare/register.html', {'form': form, 'title': 'Doctor Registration'})
@login_required
def doctor_dashboard(request):
    doctor = Doctor.objects.filter(user=request.user).first()
    if doctor is None:
        return redirect('home_redirect')
    appointments = Appointment.objects.filter(doctor=doctor).order_by('date', 'time')
    return render(request, 'fitcare/doctor_dashboard.html', {
        'doctor': doctor,
        'appointments': appointments,
        'total_count': appointments.count(),
        'upcoming_count': appointments.filter(status='scheduled').count(),
        'completed_count': appointments.filter(status='completed').count(),
    })
@login_required
def appointment_complete(request, pk):
    doctor = Doctor.objects.filter(user=request.user).first()
    if doctor is None:
        return redirect('home_redirect')
    appointment = get_object_or_404(Appointment, pk=pk, doctor=doctor)
    if request.method == 'POST':
        appointment.status = 'completed'
        appointment.save()
    return redirect('doctor_dashboard')
@login_required
def patient_dashboard(request):
    patient = Patient.objects.filter(user=request.user).first()
    if patient is None:
        return redirect('home_redirect')
    appointments = Appointment.objects.filter(patient=patient).order_by('-date', '-time')
    return render(request, 'fitcare/patient_dashboard.html', {
        'patient': patient,
        'appointments': appointments,
        'total_count': appointments.count(),
        'upcoming_count': appointments.filter(status='scheduled').count(),
        'completed_count': appointments.filter(status='completed').count(),
    })
@login_required
def home_redirect(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    if Doctor.objects.filter(user=request.user).exists():
        return redirect('doctor_dashboard')
    if Patient.objects.filter(user=request.user).exists():
        return redirect('patient_dashboard')
    return render(request, 'fitcare/home.html')   # was: redirect('home')
def home(request):
    if request.user.is_authenticated:
        return redirect('home_redirect')
    return render(request, 'fitcare/home.html')
@staff_required
def admin_dashboard(request):
    return render(request, 'fitcare/admin_dashboard.html', {
        'patient_count': Patient.objects.count(),
        'doctor_count': Doctor.objects.count(),
        'appointment_count': Appointment.objects.count(),
        'scheduled_count': Appointment.objects.filter(status='scheduled').count(),
        'recent': Appointment.objects.select_related('patient', 'doctor').order_by('-date', '-time')[:5],
    })

# (label shown, stem to match in the doctor's specialization, symptom keywords)
SPECIALTIES = [
    ("Cardiologist (heart)", "cardio", ["chest pain", "palpitation", "heartbeat", "blood pressure", "heart"]),
    ("Dermatologist (skin)", "derma", ["rash", "itch", "acne", "skin", "pimple", "hair fall", "allergy"]),
    ("Neurologist (brain and nerves)", "neuro", ["headache", "migraine", "dizzy", "dizziness", "seizure", "numbness", "memory"]),
    ("Orthopedic (bones and joints)", "ortho", ["back pain", "joint", "knee", "fracture", "bone", "shoulder", "sprain"]),
    ("ENT (ear, nose, throat)", "ent", ["ear", "throat", "sore throat", "sinus", "nose", "hearing", "tonsil"]),
    ("Gastroenterologist (stomach)", "gastro", ["stomach", "vomit", "nausea", "diarrhea", "acidity", "constipation", "abdominal"]),
    ("Pulmonologist (lungs)", "pulmo", ["cough", "breathing", "breathless", "asthma", "wheezing", "cold"]),
    ("Ophthalmologist (eyes)", "ophthal", ["eye", "vision", "blurred", "red eye"]),
    ("Gynecologist", "gyn", ["period", "pregnancy", "pregnant", "menstrual"]),
    ("Pediatrician (children)", "pediatric", ["child", "baby", "infant", "kid"]),
    ("General Physician", "general", ["fever", "tired", "fatigue", "weakness", "body pain", "chills"]),
]


def _specialty_field():
    names = [f.name for f in Doctor._meta.get_fields()]
    for candidate in ("specialization", "specialisation", "speciality", "specialty", "department"):
        if candidate in names:
            return candidate
    return None


def _doctors_for(stem):
    field = _specialty_field()
    if not field:
        return []
    doctors = Doctor.objects.filter(**{field + "__icontains": stem})[:4]
    return [{"id": d.id, "name": d.name, "spec": getattr(d, field)} for d in doctors]
EMERGENCY_WORDS = ["chest pain", "can't breathe", "cannot breathe", "severe bleeding",
                   "unconscious", "stroke", "seizure", "suicidal"]

@login_required
def symptom_helper(request):
    suggestions = []
    emergency = False
    text = ""
    if request.method == "POST":
        text = request.POST.get("symptoms", "").strip()
        lowered = text.lower()
        if lowered:
            emergency = any(word in lowered for word in EMERGENCY_WORDS)
            scored = []
            for label, stem, words in SPECIALTIES:
                hits = [w for w in words if w in lowered]
                if hits:
                    scored.append((len(hits), label, stem, hits))
            scored.sort(key=lambda row: row[0], reverse=True)
            if not scored:
                scored = [(0, "General Physician", "general", [])]
            for _, label, stem, hits in scored[:3]:
                suggestions.append({"specialty": label, "matched": hits, "doctors": _doctors_for(stem)})
    return render(request, "fitcare/symptom_helper.html",
                  {"text": text, "suggestions": suggestions, "emergency": emergency})