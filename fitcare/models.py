from django.db import models
from django.contrib.auth.models import User
class Patient(models.Model):
    name=models.CharField(max_length=100)
    age=models.PositiveBigIntegerField()
    phone=models.CharField(max_length=15)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name
class Doctor(models.Model):
    name=models.CharField(max_length=100)
    specialization=models.CharField(max_length=100)
    phone=models.CharField(max_length=15)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    is_available=models.BooleanField(default=True)
    def __str__(self):
        return f"Dr. {self.name} ({self.specialization})"
class Appointment(models.Model):
    STATUS_CHOICE=[('scheduled','Scheduled'),('completed','Completed'),('cancelled','Cancelled')]
    patient=models.ForeignKey(Patient,on_delete=models.CASCADE)
    doctor=models.ForeignKey(Doctor,on_delete=models.CASCADE)
    date=models.DateField()
    time=models.TimeField()
    reason=models.TextField(blank=True)
    status=models.CharField(max_length=20,choices=STATUS_CHOICE,default='scheduled')
    def __str__(self):
        return f"{self.patient.name} with {self.doctor.name} on {self.date}"
     
    

# Create your models here.
