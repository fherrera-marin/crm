from django.conf import settings
from django.db import models
from django.db.models import Count, Q
from django.urls import reverse
from django.utils import timezone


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

    def count_by_status(self):
        """Devuelve (etiqueta, total) para cada estado, incluidos los que tienen 0 clientes."""
        totals = dict(self.order_by().values_list("status").annotate(total=Count("id")))
        return [(label, totals.get(value, 0)) for value, label in Client.Status.choices]


class Client(models.Model):
    class Status(models.TextChoices):
        LEAD = "LEAD", "Potencial"
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        LOST = "LOST", "Perdido"

    first_name = models.CharField("Nombre", max_length=100)
    last_name = models.CharField("Apellidos", max_length=150)
    email = models.EmailField("Email", unique=True)
    phone = models.CharField("Teléfono", max_length=20, blank=True)
    position = models.CharField("Cargo", max_length=100, blank=True)
    company = models.ForeignKey(
        "companies.Company",
        verbose_name="Empresa",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clients",
    )
    status = models.CharField("Estado", max_length=10, choices=Status.choices, default=Status.LEAD)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Comercial",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clients",
    )
    notes = models.TextField("Notas", blank=True)
    created_at = models.DateTimeField("Creado", auto_now_add=True)
    updated_at = models.DateTimeField("Actualizado", auto_now=True)

    EXPORT_HEADERS = ["Nombre", "Apellidos", "Email", "Teléfono", "Cargo", "Empresa", "Estado", "Comercial", "Alta"]

    objects = ClientQuerySet.as_manager()

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):
        return reverse("clients:detail", kwargs={"pk": self.pk})

    def export_row(self):
        return [
            self.first_name,
            self.last_name,
            self.email,
            self.phone,
            self.position,
            str(self.company or ""),
            self.get_status_display(),
            str(self.assigned_to or ""),
            timezone.localtime(self.created_at).strftime("%d/%m/%Y"),
        ]
