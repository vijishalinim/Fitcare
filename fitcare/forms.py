from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Patient, Doctor, Appointment


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'age', 'phone']


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'specialization', 'phone', 'is_available']


class BookingRulesMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doctor'].queryset = Doctor.objects.filter(is_available=True)

    def clean(self):
        cleaned = super().clean()
        doctor = cleaned.get('doctor')
        day = cleaned.get('date')
        time = cleaned.get('time')
        if day and day < date.today():
            raise forms.ValidationError("You cannot book an appointment in the past.")
        if doctor and day and time:
            clash = Appointment.objects.filter(doctor=doctor, date=day, time=time).exclude(status='cancelled')
            if clash.exists():
                raise forms.ValidationError("This doctor is already booked at that time. Please choose another time.")
        return cleaned


class AppointmentForm(BookingRulesMixin, forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'date', 'time', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
        }


class PatientBookingForm(BookingRulesMixin, forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor', 'date', 'time', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
        }


class PatientRegisterForm(UserCreationForm):
    name = forms.CharField(max_length=100)
    age = forms.IntegerField(min_value=0)
    phone = forms.CharField(max_length=15)

    def save(self, commit=True):
        user = super().save(commit)
        Patient.objects.create(
            user=user,
            name=self.cleaned_data['name'],
            age=self.cleaned_data['age'],
            phone=self.cleaned_data['phone'],
        )
        return user


class DoctorRegisterForm(UserCreationForm):
    name = forms.CharField(max_length=100)
    specialization = forms.CharField(max_length=100)
    phone = forms.CharField(max_length=15)

    def save(self, commit=True):
        user = super().save(commit)
        Doctor.objects.create(
            user=user,
            name=self.cleaned_data['name'],
            specialization=self.cleaned_data['specialization'],
            phone=self.cleaned_data['phone'],
        )
        return user