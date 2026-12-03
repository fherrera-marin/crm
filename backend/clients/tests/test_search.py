from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from clients.models import Client
from companies.models import Company

User = get_user_model()


class ClientSearchViewTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.luis = User.objects.create_user("luis")
        self.manager = User.objects.create_user("jefa", role=User.Role.MANAGER)
        globex = Company.objects.create(name="Globex")
        self.marta = Client.objects.create(first_name="Marta", last_name="Ruiz", email="marta@example.com", assigned_to=self.ana)
        self.pedro = Client.objects.create(first_name="Pedro", last_name="Sanz", email="pedro@correo.es", company=globex, assigned_to=self.ana)
        self.other = Client.objects.create(first_name="Marta", last_name="Gil", email="mgil@example.com", company=globex, assigned_to=self.luis)
        self.url = reverse("clients:list")

    def test_search_by_name_email_and_company(self):
        self.client.force_login(self.ana)
        for term, expected in [("marta", [self.marta]), ("correo.es", [self.pedro]), ("globex", [self.pedro])]:
            response = self.client.get(self.url, {"q": term})
            self.assertQuerySetEqual(response.context["clients"], expected)

    def test_search_respects_permissions(self):
        self.client.force_login(self.ana)
        response = self.client.get(self.url, {"q": "Gil"})
        self.assertQuerySetEqual(response.context["clients"], [])
        self.client.force_login(self.manager)
        response = self.client.get(self.url, {"q": "Gil"})
        self.assertQuerySetEqual(response.context["clients"], [self.other])

    def test_title_shows_term_and_count(self):
        self.client.force_login(self.manager)
        response = self.client.get(self.url, {"q": "  marta "})
        self.assertContains(response, "Resultados para «marta» (2)")

    def test_no_results_shows_link_to_all(self):
        self.client.force_login(self.ana)
        response = self.client.get(self.url, {"q": "zzz"})
        self.assertContains(response, "No hay clientes que coincidan con «zzz»")
        self.assertContains(response, f'href="{self.url}"')

    def test_search_combines_with_filters(self):
        self.client.force_login(self.manager)
        response = self.client.get(self.url, {"q": "globex", "assigned_to": self.luis.pk})
        self.assertQuerySetEqual(response.context["clients"], [self.other])

    def test_pagination_keeps_search_term(self):
        for i in range(25):
            Client.objects.create(first_name="Lote", last_name=f"Prueba {i:02}", email=f"lote{i}@example.com", assigned_to=self.ana)
        self.client.force_login(self.ana)
        response = self.client.get(self.url, {"q": "lote", "status": "LEAD"})
        self.assertContains(response, "?q=lote&amp;status=LEAD&amp;page=2")
