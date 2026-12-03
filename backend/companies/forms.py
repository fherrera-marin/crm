from django import forms

from .models import Company


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "sector", "website", "phone", "city", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
