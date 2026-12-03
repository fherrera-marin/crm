from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from clients.models import Client
from interactions.models import Interaction


class InteractionModelTests(TestCase):
    def setUp(self):
        self.client_obj = Client.objects.create(first_name="Ana", last_name="García", email="ana@example.com")

    def test_is_overdue_when_next_action_is_past(self):
        interaction = Interaction(client=self.client_obj, subject="Llamada", next_action_date=timezone.localdate() - timedelta(days=1))
        self.assertTrue(interaction.is_overdue)

    def test_is_not_overdue_without_next_action(self):
        interaction = Interaction(client=self.client_obj, subject="Llamada")
        self.assertFalse(interaction.is_overdue)
