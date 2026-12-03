from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from clients.models import Client

User = get_user_model()


class ClientViewTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.luis = User.objects.create_user("luis")
        self.manager = User.objects.create_user("jefa", role=User.Role.MANAGER)
        self.own = Client.objects.create(first_name="Marta", last_name="Ruiz", email="marta@example.com", assigned_to=self.ana)
        self.other = Client.objects.create(first_name="Pedro", last_name="Sanz", email="pedro@example.com", assigned_to=self.luis, status=Client.Status.ACTIVE)

    def test_anonymous_is_redirected_to_login(self):
        response = self.client.get(reverse("clients:list"))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={reverse('clients:list')}")

    def test_sales_gets_404_on_other_client(self):
        self.client.force_login(self.ana)
        for name in ["clients:detail", "clients:update"]:
            response = self.client.get(reverse(name, args=[self.other.pk]))
            self.assertEqual(response.status_code, 404)

    def test_sales_can_open_own_client(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:detail", args=[self.own.pk]))
        self.assertContains(response, "Marta Ruiz")

    def test_manager_can_open_any_client(self):
        self.client.force_login(self.manager)
        for client in [self.own, self.other]:
            self.assertEqual(self.client.get(reverse("clients:detail", args=[client.pk])).status_code, 200)
            self.assertEqual(self.client.get(reverse("clients:update", args=[client.pk])).status_code, 200)

    def test_sales_list_shows_only_own_clients(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:list"))
        self.assertQuerySetEqual(response.context["client_list"], [self.own])

    def test_list_filters_by_status_and_ignores_invalid_values(self):
        self.client.force_login(self.manager)
        response = self.client.get(reverse("clients:list"), {"status": "ACTIVE"})
        self.assertQuerySetEqual(response.context["client_list"], [self.other])
        response = self.client.get(reverse("clients:list"), {"status": "XXX", "company": "abc", "assigned_to": "1;drop"})
        self.assertEqual(len(response.context["client_list"]), 2)

    def test_sales_cannot_filter_by_assigned_to(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:list"), {"assigned_to": self.luis.pk})
        self.assertQuerySetEqual(response.context["client_list"], [self.own])

    def test_only_manager_can_delete(self):
        self.client.force_login(self.ana)
        response = self.client.post(reverse("clients:delete", args=[self.own.pk]))
        self.assertEqual(response.status_code, 403)
        self.client.force_login(self.manager)
        response = self.client.post(reverse("clients:delete", args=[self.own.pk]))
        self.assertRedirects(response, reverse("clients:list"))
        self.assertFalse(Client.objects.filter(pk=self.own.pk).exists())


class ClientFormTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.luis = User.objects.create_user("luis")
        self.manager = User.objects.create_user("jefa", role=User.Role.MANAGER)
        self.data = {"first_name": "Marta", "last_name": "Ruiz", "email": "  Marta@Example.COM ", "status": Client.Status.LEAD}

    def test_sales_cannot_assign_client_to_someone_else(self):
        self.client.force_login(self.ana)
        self.client.post(reverse("clients:create"), {**self.data, "assigned_to": self.luis.pk})
        client = Client.objects.get()
        self.assertEqual(client.assigned_to, self.ana)

    def test_sales_cannot_reassign_on_update(self):
        client = Client.objects.create(first_name="Marta", last_name="Ruiz", email="marta@example.com", assigned_to=self.ana)
        self.client.force_login(self.ana)
        self.client.post(reverse("clients:update", args=[client.pk]), {**self.data, "assigned_to": self.luis.pk})
        client.refresh_from_db()
        self.assertEqual(client.assigned_to, self.ana)

    def test_manager_can_assign_client(self):
        self.client.force_login(self.manager)
        self.client.post(reverse("clients:create"), {**self.data, "assigned_to": self.luis.pk})
        self.assertEqual(Client.objects.get().assigned_to, self.luis)

    def test_email_is_normalized(self):
        self.client.force_login(self.ana)
        self.client.post(reverse("clients:create"), self.data)
        self.assertEqual(Client.objects.get().email, "marta@example.com")

    def test_duplicate_email_is_rejected(self):
        Client.objects.create(first_name="Otra", last_name="Persona", email="marta@example.com")
        self.client.force_login(self.ana)
        response = self.client.post(reverse("clients:create"), self.data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].has_error("email"))
