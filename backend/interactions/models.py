from django.conf import settings
from django.db import models
from django.utils import timezone


class InteractionQuerySet(models.QuerySet):
    def editable_by(self, user):
        """Un responsable edita cualquier interacción; un comercial, solo las suyas en sus clientes."""
        if user.is_manager:
            return self.all()
        return self.filter(user=user, client__assigned_to=user)


class Interaction(models.Model):
    class Kind(models.TextChoices):
        CALL = "CALL", "Llamada"
        EMAIL = "EMAIL", "Correo"
        MEETING = "MEETING", "Reunión"
        NOTE = "NOTE", "Nota"

    client = models.ForeignKey(
        "clients.Client",
        verbose_name="Cliente",
        on_delete=models.CASCADE,
        related_name="interactions",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Comercial",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="interactions",
    )
    kind = models.CharField("Tipo", max_length=10, choices=Kind.choices, default=Kind.CALL)
    date = models.DateTimeField("Fecha", default=timezone.now)
    subject = models.CharField("Asunto", max_length=200)
    notes = models.TextField("Notas", blank=True)
    next_action_date = models.DateField("Próximo seguimiento", null=True, blank=True)
    created_at = models.DateTimeField("Creada", auto_now_add=True)

    objects = InteractionQuerySet.as_manager()

    class Meta:
        verbose_name = "Interacción"
        verbose_name_plural = "Interacciones"
        ordering = ["-date"]

    def __str__(self):
        return self.subject

    @property
    def is_overdue(self):
        return self.next_action_date is not None and self.next_action_date < timezone.localdate()
