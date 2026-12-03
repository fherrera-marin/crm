from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AuthTests(TestCase):
    def setUp(self):
        self.sales = User.objects.create_user("sales", password="Prueba-1234", role=User.Role.SALES)
        self.manager = User.objects.create_user("manager", password="Prueba-1234", role=User.Role.MANAGER, is_staff=True)

    def test_anonymous_is_redirected_to_login(self):
        response = self.client.get(reverse("dashboard:index"))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next=/")

    def test_login_redirects_to_dashboard(self):
        response = self.client.post(reverse("accounts:login"), {"username": "sales", "password": "Prueba-1234"})
        self.assertRedirects(response, reverse("dashboard:index"))

    def test_logout_requires_post(self):
        self.client.force_login(self.sales)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("accounts:login"))

    def test_sales_does_not_see_admin_link(self):
        self.client.force_login(self.sales)
        response = self.client.get(reverse("dashboard:index"))
        self.assertNotContains(response, reverse("admin:index"))

    def test_manager_sees_admin_link(self):
        self.client.force_login(self.manager)
        response = self.client.get(reverse("dashboard:index"))
        self.assertContains(response, reverse("admin:index"))


class UserModelTests(TestCase):
    def test_roles(self):
        sales = User(username="s", role=User.Role.SALES)
        manager = User(username="m", role=User.Role.MANAGER)
        superuser = User(username="a", role=User.Role.SALES, is_superuser=True)
        self.assertTrue(sales.is_sales)
        self.assertFalse(sales.is_manager)
        self.assertTrue(manager.is_manager)
        self.assertTrue(superuser.is_manager)
