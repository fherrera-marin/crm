from django.contrib.auth import get_user_model
from django.test import TestCase

from clients.models import Client
from companies.models import Company

User = get_user_model()


class ClientQuerySetTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.luis = User.objects.create_user("luis")
        self.manager = User.objects.create_user("jefa", role=User.Role.MANAGER)
        acme = Company.objects.create(name="Acme")
        self.c1 = Client.objects.create(first_name="Marta", last_name="Ruiz", email="marta@example.com", assigned_to=self.ana, company=acme)
        self.c2 = Client.objects.create(first_name="Pedro", last_name="Sanz", email="pedro@globex.com", assigned_to=self.luis)
        self.c3 = Client.objects.create(first_name="Lucía", last_name="Gil", email="lucia@example.com")

    def test_sales_sees_only_own_clients(self):
        self.assertQuerySetEqual(Client.objects.visible_for(self.ana), [self.c1])

    def test_manager_sees_all_clients(self):
        self.assertEqual(Client.objects.visible_for(self.manager).count(), 3)

    def test_search_by_name_email_and_company(self):
        self.assertQuerySetEqual(Client.objects.search("marta"), [self.c1])
        self.assertQuerySetEqual(Client.objects.search("globex"), [self.c2])
        self.assertQuerySetEqual(Client.objects.search(" acme "), [self.c1])

    def test_search_with_empty_term_returns_everything(self):
        self.assertEqual(Client.objects.search("   ").count(), 3)

    def test_search_respects_visibility(self):
        self.assertQuerySetEqual(Client.objects.visible_for(self.luis).search("marta"), [])
