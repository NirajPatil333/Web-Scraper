
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("export/<int:job_id>/", views.export_csv, name="export_csv"),
    path("export-json/<int:job_id>/", views.export_json, name="export_json"),
]
