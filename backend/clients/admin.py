import csv

from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone

from interactions.models import Interaction

from .models import Client


class InteractionInline(admin.TabularInline):
    model = Interaction
    extra = 0
    fields = ["kind", "date", "subject", "user", "next_action_date"]


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ["full_name", "email", "company", "status", "assigned_to"]
    list_filter = ["status", "assigned_to", "company"]
    search_fields = ["first_name", "last_name", "email", "company__name"]
    list_select_related = ["company", "assigned_to"]
    inlines = [InteractionInline]
    actions = ["export_csv"]

    @admin.display(description="nombre", ordering="last_name")
    def full_name(self, obj):
        return obj.full_name

    @admin.action(description="Exportar seleccionados a CSV")
    def export_csv(self, request, queryset):
        filename = f"clientes_{timezone.localdate():%Y-%m-%d}.csv"
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        response.write("﻿")
        writer = csv.writer(response)
        writer.writerow(["Nombre", "Apellidos", "Email", "Teléfono", "Empresa", "Estado", "Comercial"])
        for client in queryset.select_related("company", "assigned_to"):
            writer.writerow([
                client.first_name,
                client.last_name,
                client.email,
                client.phone,
                client.company or "",
                client.get_status_display(),
                client.assigned_to or "",
            ])
        return response
