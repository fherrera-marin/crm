from django.contrib import admin

from .models import Interaction


@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ["subject", "client", "kind", "date", "user", "next_action_date"]
    list_filter = ["kind", "date", "user"]
    search_fields = ["subject", "client__first_name", "client__last_name", "client__email"]
    list_select_related = ["client", "user"]
    date_hierarchy = "date"
