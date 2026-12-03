from django.test import TestCase

from companies.models import Company


class CompanyModelTests(TestCase):
    def test_str_returns_name(self):
        company = Company.objects.create(name="Acme Ibérica")
        self.assertEqual(str(company), "Acme Ibérica")

    def test_slug_is_generated_from_name(self):
        company = Company.objects.create(name="Acme Ibérica")
        self.assertEqual(company.slug, "acme-iberica")

    def test_slug_gets_suffix_when_repeated(self):
        Company.objects.create(name="Acme")
        second = Company.objects.create(name="Acme!")
        third = Company.objects.create(name="Acme?")
        self.assertEqual(second.slug, "acme-2")
        self.assertEqual(third.slug, "acme-3")

    def test_slug_never_collides_with_create_url(self):
        company = Company.objects.create(name="New")
        self.assertEqual(company.slug, "new-2")
