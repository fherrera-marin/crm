import csv

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from openpyxl import Workbook
from openpyxl.styles import Font

from accounts.mixins import ManagerRequiredMixin
from companies.models import Company
from interactions.forms import InteractionForm

from .forms import ClientForm
from .models import Client


class ClientListView(LoginRequiredMixin, ListView):
    template_name = "clients/client_list.html"
    context_object_name = "clients"
    paginate_by = 20

    def get_queryset(self):
        user = self.request.user
        queryset = Client.objects.visible_for(user).select_related("company", "assigned_to")

        queryset = queryset.search(self.request.GET.get("q", ""))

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
        context["query"] = self.request.GET.get("q", "").strip()
        context["status_choices"] = Client.Status.choices
        context["companies"] = Company.objects.only("name")
        if self.request.user.is_manager:
            context["salespeople"] = get_user_model().objects.filter(is_active=True)
        return context


class ClientExportCSVView(ClientListView):
    def get(self, request, *args, **kwargs):
        filename = f"clientes_{timezone.localdate():%Y-%m-%d}.csv"
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        # El BOM hace que Excel abra el archivo como UTF-8 y muestre bien las tildes.
        response.write("\ufeff")
        writer = csv.writer(response)
        writer.writerow(Client.EXPORT_HEADERS)
        for client in self.get_queryset():
            writer.writerow(client.export_row())
        return response


class ClientExportExcelView(ClientListView):
    def get(self, request, *args, **kwargs):
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Clientes"
        sheet.append(Client.EXPORT_HEADERS)
        for cell in sheet[1]:
            cell.font = Font(bold=True)
        for client in self.get_queryset():
            sheet.append(client.export_row())
        for column, width in zip("ABCDEFGHI", [15, 20, 30, 15, 20, 25, 12, 20, 12]):
            sheet.column_dimensions[column].width = width

        filename = f"clientes_{timezone.localdate():%Y-%m-%d}.xlsx"
        response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        workbook.save(response)
        return response


class ClientDetailView(LoginRequiredMixin, DetailView):
    template_name = "clients/client_detail.html"
    context_object_name = "client"

    def get_queryset(self):
        return Client.objects.visible_for(self.request.user).select_related("company", "assigned_to")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["interactions"] = self.object.interactions.select_related("user")
        context["interaction_form"] = InteractionForm()
        return context


class ClientFormMixin:
    model = Client
    form_class = ClientForm
    template_name = "clients/client_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        if not self.request.user.is_manager:
            form.instance.assigned_to = self.request.user
        messages.success(self.request, "Cliente guardado correctamente.")
        return super().form_valid(form)


class ClientCreateView(LoginRequiredMixin, ClientFormMixin, CreateView):
    pass


class ClientUpdateView(LoginRequiredMixin, ClientFormMixin, UpdateView):
    context_object_name = "client"

    def get_queryset(self):
        return Client.objects.visible_for(self.request.user)


class ClientDeleteView(ManagerRequiredMixin, DeleteView):
    model = Client
    template_name = "clients/client_confirm_delete.html"
    context_object_name = "client"
    success_url = reverse_lazy("clients:list")

    def form_valid(self, form):
        messages.success(self.request, "Cliente eliminado correctamente.")
        return super().form_valid(form)
