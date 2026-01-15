# visits/forms.py
from django import forms
from .models import Visit
from medical_cards.models import MedicalCardEntry


class VisitForm(forms.ModelForm):
    class Meta:
        model = Visit
        fields = ["complaint", "anamnesis", "diagnosis", "notes", "next_visit_date"]
        widgets = {
            "next_visit_date": forms.DateInput(attrs={"type": "date"}),
        }


class MedicalCardEntryForm(forms.ModelForm):
    class Meta:
        model = MedicalCardEntry
        fields = ["entry_type", "entry_text"]
