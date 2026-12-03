from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class UserAdminTests(TestCase):
    def setUp(self):
        self.superuser = User.objects.create_superuser("admin", "admin@example.com", "Prueba-1234")
        self.manager = User.objects.create_user("jefa", role=User.Role.MANAGER, is_staff=True)
        self.manager.user_permissions.add(*Permission.objects.filter(codename__in=["view_user", "add_user", "change_user"]))
        self.client.force_login(self.manager)

    def test_manager_cannot_open_superuser(self):
        response = self.client.get(reverse("admin:accounts_user_change", args=[self.superuser.pk]))
        self.assertEqual(response.status_code, 302)
        response = self.client.get(reverse("admin:auth_user_password_change", args=[self.superuser.pk]))
        self.assertEqual(response.status_code, 404)

    def test_manager_cannot_make_himself_superuser(self):
        url = reverse("admin:accounts_user_change", args=[self.manager.pk])
        response = self.client.get(url)
        form = response.context["adminform"].form
        self.assertNotIn("is_superuser", form.fields)
