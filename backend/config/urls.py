from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("clients/", include("clients.urls")),
    path("companies/", include("companies.urls")),
    path("interactions/", include("interactions.urls")),
    path("", include("dashboard.urls")),
]
