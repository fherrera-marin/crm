from django.urls import path

from . import views

app_name = "interactions"

urlpatterns = [
    path("new/<int:client_pk>/", views.InteractionCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", views.InteractionUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", views.InteractionDeleteView.as_view(), name="delete"),
]
