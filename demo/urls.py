from django.urls import path
from . import simulacao, views

urlpatterns = [
    path("", views.home, name="home"),
    path("documento/", views.pagina_documento, name="pagina_documento"), # type: ignore
    path("documento/ficheiro/", views.ficheiro_documento, name="ficheiro_documento"), # type: ignore
    path("simular-ip/", simulacao.simula_ip, name="simular_ip"),
    path("simular-dispositivo/", simulacao.simula_dispositivo, name="simular_dispositivo"),
]