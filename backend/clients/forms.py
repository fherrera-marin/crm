from django import forms
from django.contrib.auth import get_user_model

from .models import Client


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
            "position",
            "company",
            "status",
            "assigned_to",
            "notes",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        if user.is_manager:
            self.fields["assigned_to"].queryset = get_user_model().objects.filter(is_active=True)
            self.fields["assigned_to"].empty_label = "Sin asignar"
        else:
            del self.fields["assigned_to"]

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()
