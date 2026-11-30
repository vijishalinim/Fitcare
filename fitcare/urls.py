from django.urls import path,include
from . import views
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from .api import PatientViewSet, DoctorViewSet, AppointmentViewSet

router = DefaultRouter()
router.register('patients', PatientViewSet, basename='patient')
router.register('doctors', DoctorViewSet, basename='doctor')
router.register('appointments', AppointmentViewSet, basename='appointment')
urlpatterns = [
    path('manage/', views.admin_dashboard, name='admin_dashboard'),
    path('patients/',views.patient_list,name='patient_list'),
    path('patients/add/', views.patient_add, name='patient_add'),
    path('patients/<int:pk>/edit/', views.patient_edit, name='patient_edit'),
    path('patients/<int:pk>/delete/', views.patient_delete, name='patient_delete'),
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/add/', views.doctor_add, name='doctor_add'),
    path('appointments/', views.appointment_list, name='appointment_list'),
    path('appointments/add/', views.appointment_add, name='appointment_add'),
    path('register/patient/', views.register_patient, name='register_patient'),
    path('register/doctor/', views.register_doctor, name='register_doctor'),
    path('login/', auth_views.LoginView.as_view(template_name='fitcare/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('doctor/dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('appointments/<int:pk>/complete/', views.appointment_complete, name='appointment_complete'),
    path('dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('home/', views.home_redirect, name='home_redirect'),
    path('', views.home, name='home'),
    path('symptom-helper/', views.symptom_helper, name='symptom_helper'),
    path('api/', include(router.urls)),
]