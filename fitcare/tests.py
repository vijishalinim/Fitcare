from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.db import models as dj



class BaseTest(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user("adminuser", password="Str0ng!pass", is_staff=True)
        self.plain = User.objects.create_user("plainuser", password="Str0ng!pass")


# ---------- Access control (who can open what) ----------
class AccessControlTests(BaseTest):
    PROTECTED = ["admin_dashboard", "patient_list", "doctor_list",
                 "appointment_list", "patient_add", "doctor_add", "symptom_helper"]
    ADMIN_ONLY = ["admin_dashboard", "patient_list",
                  "appointment_list", "patient_add", "doctor_add"]

    def test_anonymous_is_redirected_to_login(self):
        for name in self.PROTECTED:
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 302, f"{name} is open to anonymous users")
            self.assertIn("login", r.url, f"{name} does not redirect to login")

    def test_normal_user_cannot_open_admin_pages(self):
        self.client.force_login(self.plain)
        for name in self.ADMIN_ONLY:
            with self.subTest(page=name):
                r = self.client.get(reverse(name))
                self.assertNotEqual(r.status_code, 200, f"{name} is open to non-admin users")

    def test_normal_user_can_view_doctor_list(self):
        self.client.force_login(self.plain)
        self.assertEqual(self.client.get(reverse("doctor_list")).status_code, 200)

    def test_staff_can_open_admin_dashboard(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse("admin_dashboard")).status_code, 200)


# ---------- SQL injection ----------
class SQLInjectionTests(BaseTest):
    PAYLOADS = ["' OR '1'='1", "admin'--", "'; DROP TABLE auth_user; --", "\" OR \"\"=\""]

    def test_login_resists_sql_injection(self):
        for payload in self.PAYLOADS:
            r = self.client.post(reverse("login"), {"username": payload, "password": payload})
            self.assertNotIn("_auth_user_id", self.client.session, f"Logged in with: {payload}")
            self.assertIn(r.status_code, (200, 302, 403, 429))

    def test_symptom_helper_resists_sql_injection(self):
        self.client.force_login(self.plain)
        for payload in self.PAYLOADS:
            r = self.client.post(reverse("symptom_helper"), {"symptoms": payload})
            self.assertEqual(r.status_code, 200)
        self.assertTrue(User.objects.filter(username="plainuser").exists())  # table still alive


# ---------- XSS (script injection) ----------
class XSSTests(BaseTest):
    def test_symptom_text_is_escaped(self):
        self.client.force_login(self.plain)
        r = self.client.post(reverse("symptom_helper"),
                             {"symptoms": "<script>alert(1)</script> headache"})
        body = r.content.decode()
        self.assertNotIn("<script>alert(1)</script>", body)
        self.assertIn("&lt;script&gt;", body)


# ---------- CSRF and logout ----------
class CSRFTests(BaseTest):
    def test_login_post_without_csrf_token_is_rejected(self):
        strict = Client(enforce_csrf_checks=True)
        r = strict.post(reverse("login"), {"username": "plainuser", "password": "Str0ng!pass"})
        self.assertEqual(r.status_code, 403)

    def test_logout_requires_post(self):
        self.client.force_login(self.plain)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)


# ---------- Authentication ----------
class AuthTests(BaseTest):
    def test_wrong_password_fails(self):
        self.client.post(reverse("login"), {"username": "plainuser", "password": "wrong"})
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_correct_password_works(self):
        self.client.post(reverse("login"), {"username": "plainuser", "password": "Str0ng!pass"})
        self.assertIn("_auth_user_id", self.client.session)

    def test_passwords_are_hashed(self):
        self.assertNotEqual(self.plain.password, "Str0ng!pass")
        self.assertTrue(self.plain.password.startswith(("pbkdf2_", "argon2", "bcrypt")))


# ---------- Public pages ----------
class PublicPageTests(TestCase):
    def test_public_pages_load(self):
        for name in ["home", "login", "register_patient", "register_doctor"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_unknown_url_gives_404(self):
        self.assertEqual(self.client.get("/this-page-does-not-exist/").status_code, 404)


# ---------- Brute force lockout (django-axes) ----------
class BruteForceTests(BaseTest):
    def test_account_locks_after_repeated_failures(self):
        for _ in range(6):
            self.client.post(reverse("login"),
                             {"username": "plainuser", "password": "wrong"})
        r = self.client.post(reverse("login"),
                             {"username": "plainuser", "password": "Str0ng!pass"})
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(r.status_code, 429)
import datetime
from .models import Patient, Doctor, Appointment


class RedirectLoopTests(BaseTest):
    def test_user_without_role_does_not_loop(self):
        self.client.force_login(self.plain)
        r = self.client.get(reverse("home_redirect"), follow=True)
        self.assertEqual(r.status_code, 200)
def make(model, **given):
    """Create a model instance, filling any required field not given."""
    data = dict(given)
    for f in model._meta.concrete_fields:
        if f.primary_key or f.name in data or f.has_default() or f.null:
            continue
        if isinstance(f, dj.EmailField):
            data[f.name] = "test@example.com"
        elif isinstance(f, dj.DateTimeField):
            from django.utils import timezone
            data[f.name] = timezone.now()
        elif isinstance(f, dj.DateField):
            data[f.name] = datetime.date.today()
        elif isinstance(f, dj.TimeField):
            data[f.name] = datetime.time(10, 0)
        elif isinstance(f, (dj.IntegerField, dj.FloatField, dj.DecimalField)):
            data[f.name] = 30
        elif isinstance(f, (dj.CharField, dj.TextField)):
            data[f.name] = "test"
    return model.objects.create(**data)
class OwnershipTests(BaseTest):
    def setUp(self):
        super().setUp()
        mk = lambda n: User.objects.create_user(n, password="Str0ng!pass")
        self.u_p1, self.u_p2, self.u_d1, self.u_d2 = mk("pat1"), mk("pat2"), mk("doc1"), mk("doc2")
        self.p1 = make(Patient, user=self.u_p1, name="Pat One")
        self.p2 = make(Patient, user=self.u_p2, name="Pat Two")
        self.d1 = make(Doctor, user=self.u_d1, name="Doc One")
        self.d2 = make(Doctor, user=self.u_d2, name="Doc Two")
        self.appt = make(Appointment, patient=self.p1, doctor=self.d1,date=datetime.date.today(), time=datetime.time(10, 0),status="scheduled")

    def test_other_doctor_cannot_complete_appointment(self):
        self.client.force_login(self.u_d2)
        r = self.client.post(reverse("appointment_complete", args=[self.appt.pk]))
        self.assertEqual(r.status_code, 404)
        self.appt.refresh_from_db()
        self.assertEqual(self.appt.status, "scheduled")

    def test_patient_cannot_complete_appointment(self):
        self.client.force_login(self.u_p1)
        self.client.post(reverse("appointment_complete", args=[self.appt.pk]))
        self.appt.refresh_from_db()
        self.assertEqual(self.appt.status, "scheduled")

    def test_owner_doctor_can_complete_appointment(self):
        self.client.force_login(self.u_d1)
        self.client.post(reverse("appointment_complete", args=[self.appt.pk]))
        self.appt.refresh_from_db()
        self.assertEqual(self.appt.status, "completed")

    def test_complete_by_get_changes_nothing(self):
        self.client.force_login(self.u_d1)
        self.client.get(reverse("appointment_complete", args=[self.appt.pk]))
        self.appt.refresh_from_db()
        self.assertEqual(self.appt.status, "scheduled")

    def test_patient_sees_only_own_appointments(self):
        self.client.force_login(self.u_p2)
        r = self.client.get(reverse("patient_dashboard"))
        self.assertEqual(r.context["appointments"].count(), 0)

    def test_patient_cannot_edit_or_delete_patients(self):
        self.client.force_login(self.u_p1)
        self.client.post(reverse("patient_delete", args=[self.p2.pk]))
        self.assertTrue(Patient.objects.filter(pk=self.p2.pk).exists())
        r = self.client.get(reverse("patient_edit", args=[self.p2.pk]))
        self.assertNotEqual(r.status_code, 200)

    def test_doctor_cannot_book_for_other_patients(self):
        self.client.force_login(self.u_d1)
        r = self.client.get(reverse("appointment_add"))
        self.assertEqual(r.status_code, 302)
class APITests(BaseTest):
    def setUp(self):
        super().setUp()
        mk = lambda n: User.objects.create_user(n, password="Str0ng!pass")
        self.u_p1, self.u_p2, self.u_d1, self.u_d2 = mk("apat1"), mk("apat2"), mk("adoc1"), mk("adoc2")
        self.p1 = make(Patient, user=self.u_p1, name="Pat One")
        self.p2 = make(Patient, user=self.u_p2, name="Pat Two")
        self.d1 = make(Doctor, user=self.u_d1, name="Doc One")
        self.d2 = make(Doctor, user=self.u_d2, name="Doc Two")
        self.appt = make(Appointment, patient=self.p1, doctor=self.d1,
                         date=datetime.date.today(), time=datetime.time(10, 0),
                         status="scheduled")

    def test_anonymous_cannot_use_api(self):
        for name in ["doctor-list", "patient-list", "appointment-list"]:
            self.assertIn(self.client.get(reverse(name)).status_code, (401, 403), name)

    def test_patient_can_list_doctors(self):
        self.client.force_login(self.u_p1)
        r = self.client.get(reverse("doctor-list"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.json()), 2)

    def test_login_account_is_not_exposed(self):
        self.client.force_login(self.u_p1)
        for item in self.client.get(reverse("doctor-list")).json():
            self.assertNotIn("user", item)

    def test_patient_cannot_list_patients(self):
        self.client.force_login(self.u_p1)
        self.assertEqual(self.client.get(reverse("patient-list")).status_code, 403)

    def test_staff_can_list_patients(self):
        self.client.force_login(self.staff)
        r = self.client.get(reverse("patient-list"))
        self.assertEqual(r.status_code, 200)
        for item in r.json():
            self.assertNotIn("user", item)

    def test_patient_sees_only_own_appointments(self):
        self.client.force_login(self.u_p1)
        self.assertEqual(len(self.client.get(reverse("appointment-list")).json()), 1)
        self.client.force_login(self.u_p2)
        self.assertEqual(len(self.client.get(reverse("appointment-list")).json()), 0)

    def test_doctor_sees_only_own_appointments(self):
        self.client.force_login(self.u_d2)
        self.assertEqual(len(self.client.get(reverse("appointment-list")).json()), 0)
        self.client.force_login(self.u_d1)
        self.assertEqual(len(self.client.get(reverse("appointment-list")).json()), 1)

    def test_cannot_read_other_users_appointment_by_id(self):
        self.client.force_login(self.u_p2)
        r = self.client.get(reverse("appointment-detail", args=[self.appt.pk]))
        self.assertEqual(r.status_code, 404)

    def test_api_is_read_only(self):
        self.client.force_login(self.staff)
        for name in ["doctor-list", "patient-list", "appointment-list"]:
            r = self.client.post(reverse(name), {"name": "x"})
            self.assertIn(r.status_code, (403, 405), name)
        r = self.client.delete(reverse("appointment-detail", args=[self.appt.pk]))
        self.assertIn(r.status_code, (403, 405))
        self.assertTrue(Appointment.objects.filter(pk=self.appt.pk).exists())

    def test_sql_injection_in_query_string(self):
        self.client.force_login(self.u_p1)
        r = self.client.get(reverse("doctor-list") + "?search=' OR '1'='1'; DROP TABLE auth_user;--")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(User.objects.filter(username="apat1").exists())

    def test_responses_are_json(self):
        self.client.force_login(self.u_p1)
        r = self.client.get(reverse("doctor-list"))
        self.assertIn("application/json", r["Content-Type"])