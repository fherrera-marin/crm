from datetime import date, datetime, time

from django.conf import settings
from django.db import models
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.utils import timezone

from clients.models import Client


class InteractionQuerySet(models.QuerySet):
    def visible_for(self, user):
        return self.filter(client__in=Client.objects.visible_for(user))

    def overdue(self):
        return self.filter(next_action_date__lt=timezone.localdate())

    def this_month(self):
        today = timezone.localdate()
        return self.filter(date__year=today.year, date__month=today.month)

    def count_by_month(self, months=6):
        """Devuelve (primer día del mes, total) de los últimos meses, incluido el actual y los que tienen 0."""
        today = timezone.localdate()
        year, month = today.year, today.month
        month_starts = []
        for _ in range(months):
            month_starts.append(date(year, month, 1))
            month -= 1
            if month == 0:
                year, month = year - 1, 12
        month_starts.reverse()

        since = timezone.make_aware(datetime.combine(month_starts[0], time.min))
        rows = (
            self.filter(date__gte=since)
            .annotate(month=TruncMonth("date"))
            .order_by()
            .values("month")
            .annotate(total=Count("id"))
        )
        totals = {row["month"].date(): row["total"] for row in rows}
        return [(start, totals.get(start, 0)) for start in month_starts]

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
