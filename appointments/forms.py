# appointments/forms.py
from django import forms
from django.core.exceptions import ValidationError

from .models import Appointment


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["pet", "vet", "scheduled_from", "scheduled_to", "status"]
        widgets = {
            "scheduled_from": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "scheduled_to": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def clean(self):
        cleaned = super().clean()

        scheduled_from = cleaned.get("scheduled_from")
        scheduled_to = cleaned.get("scheduled_to")
        vet = cleaned.get("vet")

        if scheduled_from and scheduled_to and scheduled_from >= scheduled_to:
            raise ValidationError("Время окончания должно быть позже времени начала.")

        # Проверка пересечений по времени
        if scheduled_from and scheduled_to and vet:
            instance = self.instance
            instance.pet = cleaned.get("pet") or instance.pet
            instance.vet = vet
            instance.scheduled_from = scheduled_from
            instance.scheduled_to = scheduled_to
            instance.status = cleaned.get("status") or instance.status

            if hasattr(instance, "check_availability"):
                ok = instance.check_availability()
                if ok is False:
                    raise ValidationError("Это время занято: у врача уже есть запись.")
            # Если в модели нет метода, то можно просто оставить без проверки
        return cleaned
