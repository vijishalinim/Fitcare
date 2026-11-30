from rest_framework import serializers, viewsets, permissions
from .models import Patient, Doctor, Appointment


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        exclude = ['user']          # never expose the login account


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        exclude = ['user']


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = '__all__'


class PatientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAdminUser]       # staff only


class DoctorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer                  # any logged-in user


class AppointmentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Appointment.objects.all()
        doctor = Doctor.objects.filter(user=user).first()
        if doctor:
            return Appointment.objects.filter(doctor=doctor)
        patient = Patient.objects.filter(user=user).first()
        if patient:
            return Appointment.objects.filter(patient=patient)
        return Appointment.objects.none()