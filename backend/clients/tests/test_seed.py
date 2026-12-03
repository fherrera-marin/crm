from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from clients.models import Client
from companies.models import Company
from interactions.models import Interaction

User = get_user_model()


class SeedCommandTests(TestCase):
    def test_seed_creates_data(self):
        call_command("seed", stdout=StringIO())
        self.assertEqual(User.objects.filter(role=User.Role.MANAGER).count(), 1)
        self.assertEqual(User.objects.filter(role=User.Role.SALES).count(), 3)
        self.assertEqual(Company.objects.count(), 10)
        self.assertEqual(Client.objects.count(), 60)
        self.assertGreater(Interaction.objects.count(), 150)
        self.assertTrue(User.objects.get(username="lmendez").check_password("Gestion-Crm-2026"))

    def test_seed_is_idempotent(self):
        call_command("seed", stdout=StringIO())
        counts = (User.objects.count(), Company.objects.count(), Client.objects.count(), Interaction.objects.count())
        call_command("seed", stdout=StringIO())
        self.assertEqual(counts, (User.objects.count(), Company.objects.count(), Client.objects.count(), Interaction.objects.count()))
