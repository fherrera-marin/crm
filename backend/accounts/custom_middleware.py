from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.urls import reverse


class DemoLoginMiddleware:
    """En modo demostración, inicia sesión como el usuario de demo a quien entra sin sesión."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if settings.DEMO_MODE and not request.user.is_authenticated and not self.is_excluded(request.path):
            user = get_user_model().objects.filter(
                username=settings.DEMO_USERNAME,
                is_active=True,
                is_superuser=False,
            ).first()
            if user:
                login(request, user, backend="django.contrib.auth.backends.ModelBackend")
                messages.info(
                    request,
                    f"Modo demostración: has entrado como {user.get_full_name()} ({user.get_role_display()}). "
                    "Cierra sesión para entrar con otro usuario.",
                )

        return self.get_response(request)

    def is_excluded(self, path):
        # Desde el login y el admin se puede entrar con otro usuario; si no, cerrar sesión
        # devolvería siempre al usuario de demo.
        return path == reverse(settings.LOGIN_URL) or path.startswith(reverse("admin:index"))
