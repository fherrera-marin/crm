import csv
import io

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from openpyxl import load_workbook

from clients.models import Client

User = get_user_model()


class ClientExportTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.luis = User.objects.create_user("luis")
        self.manager = User.objects.create_user("jefa", role=User.Role.MANAGER)
        Client.objects.create(first_name="Marta", last_name="Ruiz Peña", email="marta@example.com", assigned_to=self.ana, status=Client.Status.ACTIVE)
        Client.objects.create(first_name="Íñigo", last_name="Sanz", email="inigo@example.com", assigned_to=self.ana)
        Client.objects.create(first_name="Pedro", last_name="Gil", email="pedro@example.com", assigned_to=self.luis, status=Client.Status.ACTIVE)

    def read_csv(self, response):
        content = response.content.decode("utf-8")
        self.assertTrue(content.startswith("﻿"))
        return list(csv.reader(io.StringIO(content.lstrip("﻿"))))

    def test_csv_content_type_and_filename(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:export_csv"))
        self.assertEqual(response["Content-Type"], "text/csv")
        self.assertRegex(response["Content-Disposition"], r'attachment; filename="clientes_\d{4}-\d{2}-\d{2}\.csv"')

    def test_csv_rows_match_filtered_list(self):
        self.client.force_login(self.manager)
        params = {"status": "ACTIVE", "q": "a"}
        listed = self.client.get(reverse("clients:list"), params).context["paginator"].count
        rows = self.read_csv(self.client.get(reverse("clients:export_csv"), params))
        self.assertEqual(rows[0], Client.EXPORT_HEADERS)
        self.assertEqual(len(rows) - 1, listed)
        self.assertEqual(listed, 2)

    def test_sales_export_only_contains_own_clients(self):
        self.client.force_login(self.ana)
        rows = self.read_csv(self.client.get(reverse("clients:export_csv"), {"assigned_to": self.luis.pk}))
        emails = {row[2] for row in rows[1:]}
        self.assertEqual(emails, {"marta@example.com", "inigo@example.com"})

    def test_csv_keeps_accents(self):
        self.client.force_login(self.ana)
        rows = self.read_csv(self.client.get(reverse("clients:export_csv")))
        self.assertIn("Íñigo", [row[0] for row in rows])

    def test_excel_export(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:export_excel"), {"status": "ACTIVE"})
        self.assertEqual(response["Content-Type"], "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        sheet = load_workbook(io.BytesIO(response.content)).active
        self.assertTrue(sheet["A1"].font.bold)
        self.assertEqual(sheet.max_row - 1, 1)
        self.assertEqual(sheet["B2"].value, "Ruiz Peña")

    def test_anonymous_cannot_export(self):
        response = self.client.get(reverse("clients:export_csv"))
        self.assertEqual(response.status_code, 302)
