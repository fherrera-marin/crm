from django.contrib import admin

from .models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ["name", "sector", "city", "phone"]
    list_filter = ["sector", "city"]
    search_fields = ["name", "city"]
    prepopulated_fields = {"slug": ["name"]}
