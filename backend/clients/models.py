from django.conf import settings
from django.db import models
from django.db.models import Q
from django.urls import reverse


class ClientQuerySet(models.QuerySet):
    def visible_for(self, user):
        """Responsables y superusuarios ven todos los clientes; un comercial, solo los suyos."""
        if user.is_manager:
            return self.all()
        return self.filter(assigned_to=user)

    def search(self, term):
        term = term.strip()
        if not term:
            return self
        return self.filter(
            Q(first_name__icontains=term)
            | Q(last_name__icontains=term)
            | Q(email__icontains=term)
            | Q(company__name__icontains=term)
        )


class Client(models.Model):
    class Status(models.TextChoices):
        LEAD = "LEAD", "Potencial"
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        LOST = "LOST", "Perdido"

    first_name = models.CharField("nombre", max_length=100)
    last_name = models.CharField("apellidos", max_length=150)
    email = models.EmailField("email", unique=True)
    phone = models.CharField("teléfono", max_length=20, blank=True)
    position = models.CharField("cargo", max_length=100, blank=True)
    company = models.ForeignKey(
        "companies.Company",
        verbose_name="empresa",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clients",
    )
    status = models.CharField("estado", max_length=10, choices=Status.choices, default=Status.LEAD)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="comercial",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clients",
    )
    notes = models.TextField("notas", blank=True)
    created_at = models.DateTimeField("creado", auto_now_add=True)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    objects = ClientQuerySet.as_manager()

    class Meta:
        verbose_name = "cliente"
        verbose_name_plural = "clientes"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):
        return reverse("clients:detail", kwargs={"pk": self.pk})
