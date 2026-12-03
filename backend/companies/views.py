from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.mixins import ManagerRequiredMixin
from clients.models import Client

from .forms import CompanyForm
from .models import Company


class CompanyListView(LoginRequiredMixin, ListView):
    template_name = "companies/company_list.html"
    context_object_name = "companies"
    paginate_by = 20

    def get_queryset(self):
        return Company.objects.annotate(num_clients=Count("clients"))


class CompanyDetailView(LoginRequiredMixin, DetailView):
    model = Company
    template_name = "companies/company_detail.html"
    context_object_name = "company"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["clients"] = (
            Client.objects.visible_for(self.request.user)
            .filter(company=self.object)
            .select_related("company", "assigned_to")
        )
        return context


class CompanyFormMixin:
    model = Company
    form_class = CompanyForm
    template_name = "companies/company_form.html"
    context_object_name = "company"

    def form_valid(self, form):
        messages.success(self.request, "Empresa guardada correctamente.")
        return super().form_valid(form)


class CompanyCreateView(LoginRequiredMixin, CompanyFormMixin, CreateView):
    pass


class CompanyUpdateView(LoginRequiredMixin, CompanyFormMixin, UpdateView):
    pass


class CompanyDeleteView(ManagerRequiredMixin, DeleteView):
    model = Company
    template_name = "companies/company_confirm_delete.html"
    context_object_name = "company"
    success_url = reverse_lazy("companies:list")

    def form_valid(self, form):
        messages.success(self.request, "Empresa eliminada correctamente.")
        return super().form_valid(form)
