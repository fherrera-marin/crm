from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        SALES = "SALES", "Comercial"
        MANAGER = "MANAGER", "Responsable"

    role = models.CharField("rol", max_length=10, choices=Role.choices, default=Role.SALES)
    phone = models.CharField("teléfono", max_length=20, blank=True)

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"
        ordering = ["username"]

    @property
    def is_manager(self):
        return self.role == self.Role.MANAGER or self.is_superuser

    @property
    def is_sales(self):
        return self.role == self.Role.SALES
