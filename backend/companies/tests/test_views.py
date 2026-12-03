from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from clients.models import Client
from companies.models import Company

User = get_user_model()


class CompanyViewTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.luis = User.objects.create_user("luis")
        self.manager = User.objects.create_user("jefa", role=User.Role.MANAGER)
        self.acme = Company.objects.create(name="Acme")
        Client.objects.create(first_name="Marta", last_name="Ruiz", email="marta@example.com", company=self.acme, assigned_to=self.ana)
        Client.objects.create(first_name="Pedro", last_name="Sanz", email="pedro@example.com", company=self.acme, assigned_to=self.luis)

    def test_list_counts_clients(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("companies:list"))
        self.assertEqual(response.context["companies"][0].num_clients, 2)

    def test_detail_shows_only_visible_clients(self):
        self.client.force_login(self.ana)
        response = self.client.get(self.acme.get_absolute_url())
        self.assertContains(response, "Marta Ruiz")
        self.assertNotContains(response, "Pedro Sanz")

    def test_sales_can_create_company(self):
        self.client.force_login(self.ana)
        response = self.client.post(reverse("companies:create"), {"name": "Globex", "sector": Company.Sector.SERVICES})
        company = Company.objects.get(name="Globex")
        self.assertRedirects(response, company.get_absolute_url())

    def test_only_manager_can_delete_and_clients_are_kept(self):
        url = reverse("companies:delete", args=[self.acme.slug])
        self.client.force_login(self.ana)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(self.manager)
        self.assertRedirects(self.client.post(url), reverse("companies:list"))
        self.assertEqual(Client.objects.filter(company__isnull=True).count(), 2)
