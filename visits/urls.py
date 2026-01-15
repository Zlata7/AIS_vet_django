# visits/urls.py
from django.urls import path
from . import views

app_name = "visits"

urlpatterns = [
    path("from-appointment/<int:appointment_id>/", views.create_from_appointment, name="create_from_appointment"),
    path("<int:pk>/", views.visit_detail, name="detail"),
    path("<int:pk>/start/", views.start_visit, name="start"),
    path("<int:pk>/close/", views.close_visit, name="close"),
]
