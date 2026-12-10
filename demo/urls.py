from django.urls import path
from . import simulacao, views

urlpatterns = [
    path("", views.home, name="home"),
    path("download/", views.download, name="download"), #type: ignore
    path("simular-ip/", simulacao.simula_ip, name="simular_ip"),
]