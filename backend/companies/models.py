from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Company(models.Model):
    class Sector(models.TextChoices):
        TECHNOLOGY = "TECHNOLOGY", "Tecnología"
        INDUSTRY = "INDUSTRY", "Industria"
        SERVICES = "SERVICES", "Servicios"
        RETAIL = "RETAIL", "Comercio"
        HEALTH = "HEALTH", "Salud"
        EDUCATION = "EDUCATION", "Educación"
        OTHER = "OTHER", "Otro"

    name = models.CharField("nombre", max_length=150, unique=True)
    slug = models.SlugField("slug", max_length=170, unique=True, blank=True)
    sector = models.CharField("sector", max_length=20, choices=Sector.choices, default=Sector.OTHER)
    website = models.URLField("web", blank=True)
    phone = models.CharField("teléfono", max_length=20, blank=True)
    city = models.CharField("ciudad", max_length=100, blank=True)
    notes = models.TextField("notas", blank=True)
    created_at = models.DateTimeField("creada", auto_now_add=True)
    updated_at = models.DateTimeField("actualizada", auto_now=True)

    class Meta:
        verbose_name = "empresa"
        verbose_name_plural = "empresas"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("companies:detail", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._unique_slug()
        super().save(*args, **kwargs)

    def _unique_slug(self):
        base = slugify(self.name) or "empresa"
        slug = base
        n = 2
        while Company.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base}-{n}"
            n += 1
        return slug
