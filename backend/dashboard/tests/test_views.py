from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from clients.models import Client
from interactions.models import Interaction

User = get_user_model()


class DashboardTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.luis = User.objects.create_user("luis")
        self.manager = User.objects.create_user("jefa", role=User.Role.MANAGER)
        marta = Client.objects.create(first_name="Marta", last_name="Ruiz", email="marta@example.com", assigned_to=self.ana, status=Client.Status.ACTIVE)
        pedro = Client.objects.create(first_name="Pedro", last_name="Sanz", email="pedro@example.com", assigned_to=self.luis)
        Client.objects.create(first_name="Lucía", last_name="Gil", email="lucia@example.com")
        yesterday = timezone.localdate() - timedelta(days=1)
        Interaction.objects.create(client=marta, user=self.ana, subject="Llamada", next_action_date=yesterday)
        Interaction.objects.create(client=pedro, user=self.luis, subject="Correo")
        Interaction.objects.create(client=pedro, user=self.luis, subject="Antigua", date=timezone.now() - timedelta(days=400))
        self.url = reverse("dashboard:index")

    def test_sales_sees_only_own_numbers(self):
        self.client.force_login(self.ana)
        context = self.client.get(self.url).context
        self.assertEqual(context["total_clients"], 1)
        self.assertEqual(context["interactions_this_month"], 1)
        self.assertEqual(context["overdue_follow_ups"], 1)
        self.assertEqual(context["status_chart"]["data"], [0, 1, 0, 0])
        self.assertNotIn("salespeople", context)

    def test_manager_sees_everything_and_team_table(self):
        self.client.force_login(self.manager)
        response = self.client.get(self.url)
        context = response.context
        self.assertEqual(context["total_clients"], 3)
        self.assertEqual(context["interactions_this_month"], 2)
        self.assertEqual(context["unassigned_clients"], 1)
        self.assertEqual({p.username: p.num_clients for p in context["salespeople"]}, {"ana": 1, "luis": 1})
        self.assertContains(response, "Clientes por comercial")

    def test_month_chart_has_six_months_ending_this_month(self):
        self.client.force_login(self.manager)
        chart = self.client.get(self.url).context["month_chart"]
        self.assertEqual(len(chart["labels"]), 6)
        self.assertEqual(chart["data"][-1], 2)
        self.assertEqual(sum(chart["data"]), 2)

    def test_chart_data_is_passed_with_json_script(self):
        self.client.force_login(self.ana)
        response = self.client.get(self.url)
        self.assertContains(response, '<script id="status-data" type="application/json">')
        self.assertContains(response, '<script id="month-data" type="application/json">')
