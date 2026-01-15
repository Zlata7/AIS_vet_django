# medical_cards/urls.py
from django.urls import path
from . import views

app_name = "medical_cards"

urlpatterns = [
    path("pet/<int:pet_id>/", views.pet_card, name="pet_card"),
]
