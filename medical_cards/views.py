# medical_cards/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404

from pets.models import Pet
from .models import MedicalCardEntry


@login_required
def pet_card(request, pet_id: int):
    pet = get_object_or_404(Pet, pk=pet_id)
    entries = MedicalCardEntry.objects.filter(visit__appointment__pet=pet).select_related("visit", "author").order_by("-created_at")
    return render(request, "medical_cards/pet_card.html", {"pet": pet, "entries": entries})
