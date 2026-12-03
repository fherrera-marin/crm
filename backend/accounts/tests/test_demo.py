from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

User = get_user_model()


class DemoModeTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user("lmendez", first_name="Laura", last_name="Méndez", role=User.Role.MANAGER)

    def test_without_demo_mode_visitor_goes_to_login(self):
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.status_code, 302)

    @override_settings(DEMO_MODE=True)
    def test_demo_mode_logs_visitor_in_as_manager(self):
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["user"], self.manager)
        self.assertContains(response, "Modo demostración")

    @override_settings(DEMO_MODE=True)
    def test_login_page_still_allows_other_users(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertFalse(response.context["user"].is_authenticated)

    @override_settings(DEMO_MODE=True)
    def test_after_logout_the_login_form_is_shown(self):
        self.client.get(reverse("dashboard:index"))
        response = self.client.post(reverse("accounts:logout"), follow=True)
        self.assertContains(response, "Iniciar sesión")
        self.assertFalse(response.context["user"].is_authenticated)

    @override_settings(DEMO_MODE=True, DEMO_USERNAME="admin")
    def test_demo_user_is_never_a_superuser(self):
        User.objects.create_superuser("admin", "admin@example.com", "Prueba-1234")
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.status_code, 302)
