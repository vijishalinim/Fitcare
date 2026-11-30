from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Patient,Doctor, Appointment

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'age', 'phone']
class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'date', 'time', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
        }
class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'specialization', 'phone', 'is_available']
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
class PatientBookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor', 'date', 'time', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
        }