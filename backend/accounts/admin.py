from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ["username", "first_name", "last_name", "email", "role", "is_active"]
    list_filter = ["role", "is_active", "is_staff"]
    fieldsets = UserAdmin.fieldsets + (("CRM", {"fields": ["role", "phone"]}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("CRM", {"fields": ["first_name", "last_name", "email", "role", "phone"]}),)

    def get_readonly_fields(self, request, obj=None):
        # Un responsable gestiona usuarios, pero no puede darse (ni dar) privilegios de admin.
        if request.user.is_superuser:
            return super().get_readonly_fields(request, obj)
        return ["is_superuser", "is_staff", "groups", "user_permissions", "last_login", "date_joined"]

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        return queryset.filter(is_superuser=False)
