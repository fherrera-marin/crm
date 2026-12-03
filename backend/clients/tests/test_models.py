from django.test import TestCase

from clients.models import Client


class ClientModelTests(TestCase):
    def setUp(self):
        self.client_obj = Client.objects.create(first_name="Ana", last_name="García López", email="ana@example.com")

    def test_full_name(self):
        self.assertEqual(self.client_obj.full_name, "Ana García López")

    def test_str_returns_full_name(self):
        self.assertEqual(str(self.client_obj), "Ana García López")

    def test_default_status_is_lead(self):
        self.assertEqual(self.client_obj.status, Client.Status.LEAD)
