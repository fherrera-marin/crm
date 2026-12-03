from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.views.generic import CreateView, DeleteView, UpdateView

from clients.models import Client

from .forms import InteractionForm
from .models import Interaction


class InteractionCreateView(LoginRequiredMixin, CreateView):
    model = Interaction
    form_class = InteractionForm
    template_name = "interactions/interaction_form.html"

    def get_client(self):
        # Se busca aquí y no en dispatch(): el dispatch() propio se ejecutaría
        # antes que el de LoginRequiredMixin, con un usuario anónimo.
        if not hasattr(self, "client"):
            visible = Client.objects.visible_for(self.request.user)
            self.client = get_object_or_404(visible, pk=self.kwargs["client_pk"])
        return self.client

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["client"] = self.get_client()
        return context

    def form_valid(self, form):
        form.instance.client = self.get_client()
        form.instance.user = self.request.user
        messages.success(self.request, "Interacción registrada correctamente.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.client.get_absolute_url()


class InteractionEditMixin:
    model = Interaction
    context_object_name = "interaction"

    def get_queryset(self):
        return Interaction.objects.editable_by(self.request.user).select_related("client")

    def get_success_url(self):
        return self.object.client.get_absolute_url()


class InteractionUpdateView(LoginRequiredMixin, InteractionEditMixin, UpdateView):
    form_class = InteractionForm
    template_name = "interactions/interaction_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["client"] = self.object.client
        return context

    def form_valid(self, form):
        messages.success(self.request, "Interacción guardada correctamente.")
        return super().form_valid(form)


class InteractionDeleteView(LoginRequiredMixin, InteractionEditMixin, DeleteView):
    template_name = "interactions/interaction_confirm_delete.html"

    def form_valid(self, form):
        messages.success(self.request, "Interacción eliminada correctamente.")
        return super().form_valid(form)
