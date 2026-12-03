from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from clients.models import Client
from interactions.models import Interaction

User = get_user_model()


class InteractionViewTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.luis = User.objects.create_user("luis")
        self.manager = User.objects.create_user("jefa", role=User.Role.MANAGER)
        self.own = Client.objects.create(first_name="Marta", last_name="Ruiz", email="marta@example.com", assigned_to=self.ana)
        self.other = Client.objects.create(first_name="Pedro", last_name="Sanz", email="pedro@example.com", assigned_to=self.luis)
        self.data = {"kind": Interaction.Kind.CALL, "date": "2026-12-01T10:00", "subject": "Primera llamada"}

    def test_create_assigns_client_and_user_on_server(self):
        self.client.force_login(self.ana)
        response = self.client.post(reverse("interactions:create", args=[self.own.pk]), {**self.data, "user": self.luis.pk})
        self.assertRedirects(response, self.own.get_absolute_url())
        interaction = Interaction.objects.get()
        self.assertEqual(interaction.client, self.own)
        self.assertEqual(interaction.user, self.ana)

    def test_sales_cannot_add_interaction_to_other_client(self):
        self.client.force_login(self.ana)
        response = self.client.post(reverse("interactions:create", args=[self.other.pk]), self.data)
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Interaction.objects.exists())

    def test_only_author_or_manager_can_edit(self):
        interaction = Interaction.objects.create(client=self.own, user=self.ana, subject="Llamada")
        url = reverse("interactions:update", args=[interaction.pk])
        self.client.force_login(self.luis)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.ana)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_sales_cannot_edit_manager_interaction_on_own_client(self):
        interaction = Interaction.objects.create(client=self.own, user=self.manager, subject="Reunión")
        self.client.force_login(self.ana)
        response = self.client.post(reverse("interactions:delete", args=[interaction.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Interaction.objects.filter(pk=interaction.pk).exists())

    def test_author_can_delete(self):
        interaction = Interaction.objects.create(client=self.own, user=self.ana, subject="Llamada")
        self.client.force_login(self.ana)
        response = self.client.post(reverse("interactions:delete", args=[interaction.pk]))
        self.assertRedirects(response, self.own.get_absolute_url())
        self.assertFalse(Interaction.objects.exists())

    def test_client_detail_shows_history_and_overdue(self):
        Interaction.objects.create(client=self.own, user=self.ana, subject="Seguimiento", next_action_date="2020-01-01")
        self.client.force_login(self.ana)
        response = self.client.get(self.own.get_absolute_url())
        self.assertContains(response, "Seguimiento")
        self.assertContains(response, "interaction-item--overdue")
