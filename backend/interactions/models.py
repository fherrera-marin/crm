from django.conf import settings
from django.db import models
from django.utils import timezone


class Interaction(models.Model):
    class Kind(models.TextChoices):
        CALL = "CALL", "Llamada"
        EMAIL = "EMAIL", "Correo"
        MEETING = "MEETING", "Reunión"
        NOTE = "NOTE", "Nota"

    client = models.ForeignKey(
        "clients.Client",
        verbose_name="cliente",
        on_delete=models.CASCADE,
        related_name="interactions",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="comercial",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="interactions",
    )
    kind = models.CharField("tipo", max_length=10, choices=Kind.choices, default=Kind.CALL)
    date = models.DateTimeField("fecha", default=timezone.now)
    subject = models.CharField("asunto", max_length=200)
    notes = models.TextField("notas", blank=True)
    next_action_date = models.DateField("próximo seguimiento", null=True, blank=True)
    created_at = models.DateTimeField("creada", auto_now_add=True)

    class Meta:
        verbose_name = "interacción"
        verbose_name_plural = "interacciones"
        ordering = ["-date"]

    def __str__(self):
        return self.subject

    @property
    def is_overdue(self):
        return self.next_action_date is not None and self.next_action_date < timezone.localdate()
