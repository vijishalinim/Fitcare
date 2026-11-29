from django.shortcuts import render
from .models import Patient
def patient_list(request):
    patients=Patient.objects.all()
    return render(request, 'fitcare/patient_list.html',{'patients':patients})

# Create your views here.
