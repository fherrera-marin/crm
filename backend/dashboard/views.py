from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.utils.formats import date_format
from django.views.generic import TemplateView

from clients.models import Client
from interactions.models import Interaction


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        clients = Client.objects.visible_for(user)
        interactions = Interaction.objects.visible_for(user)

        clients_by_status = clients.count_by_status()
        interactions_by_month = interactions.count_by_month(6)

        context["total_clients"] = clients.count()
        context["clients_by_status"] = clients_by_status
        context["interactions_this_month"] = interactions.this_month().count()
        context["overdue_follow_ups"] = interactions.overdue().count()
        context["status_chart"] = {
            "labels": [label for label, total in clients_by_status],
            "data": [total for label, total in clients_by_status],
        }
        context["month_chart"] = {
            "labels": [date_format(month, "F Y") for month, total in interactions_by_month],
            "data": [total for month, total in interactions_by_month],
        }

        if user.is_manager:
            context["salespeople"] = (
                get_user_model().objects
                .filter(role=get_user_model().Role.SALES, is_active=True)
                .annotate(num_clients=Count("clients"))
                .order_by("-num_clients", "first_name")
            )
            context["unassigned_clients"] = Client.objects.filter(assigned_to__isnull=True).count()
        return context
