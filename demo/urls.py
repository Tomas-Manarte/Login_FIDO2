from django.urls import path
from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"), 
    path("download/", views.download, name="download"),] # type: ignore
