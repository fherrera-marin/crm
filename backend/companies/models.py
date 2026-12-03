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

    name = models.CharField("Nombre", max_length=150, unique=True)
    slug = models.SlugField("Slug", max_length=170, unique=True, blank=True)
    sector = models.CharField("Sector", max_length=20, choices=Sector.choices, default=Sector.OTHER)
    website = models.URLField("Web", blank=True)
    phone = models.CharField("Teléfono", max_length=20, blank=True)
    city = models.CharField("Ciudad", max_length=100, blank=True)
    notes = models.TextField("Notas", blank=True)
    created_at = models.DateTimeField("Creada", auto_now_add=True)
    updated_at = models.DateTimeField("Actualizada", auto_now=True)

    class Meta:
        verbose_name = "Empresa"
        verbose_name_plural = "Empresas"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("companies:detail", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            slug_base = slugify(self.name)[:160] or "empresa"
            slug = slug_base
            for i in range(2, 1000):
                # "new" está reservado para la URL de crear empresa.
                if slug != "new" and not Company.objects.filter(slug=slug).exists():
                    break
                slug = f"{slug_base}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)
