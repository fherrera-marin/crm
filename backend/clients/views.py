from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.mixins import ManagerRequiredMixin
from companies.models import Company

from .forms import ClientForm
from .models import Client


class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    paginate_by = 20

    def get_queryset(self):
        user = self.request.user
        queryset = Client.objects.visible_for(user).select_related("company", "assigned_to")

        status = self.request.GET.get("status", "")
        if status in Client.Status.values:
            queryset = queryset.filter(status=status)

        company = self.request.GET.get("company", "")
        if company.isdigit():
            queryset = queryset.filter(company_id=company)

        assigned_to = self.request.GET.get("assigned_to", "")
        if user.is_manager and assigned_to.isdigit():
            queryset = queryset.filter(assigned_to_id=assigned_to)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = Client.Status.choices
        context["companies"] = Company.objects.only("name")
        if self.request.user.is_manager:
            context["salespeople"] = get_user_model().objects.filter(is_active=True)
        return context


class ClientDetailView(LoginRequiredMixin, DetailView):
    def get_queryset(self):
        return Client.objects.visible_for(self.request.user).select_related("company", "assigned_to")


class ClientFormMixin(SuccessMessageMixin):
    model = Client
    form_class = ClientForm
    success_message = "Cliente guardado correctamente."

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        if not self.request.user.is_manager:
            form.instance.assigned_to = self.request.user
        return super().form_valid(form)


class ClientCreateView(LoginRequiredMixin, ClientFormMixin, CreateView):
    pass


class ClientUpdateView(LoginRequiredMixin, ClientFormMixin, UpdateView):
    def get_queryset(self):
        return Client.objects.visible_for(self.request.user)


class ClientDeleteView(LoginRequiredMixin, ManagerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Client
    success_url = reverse_lazy("clients:list")
    success_message = "Cliente eliminado correctamente."
