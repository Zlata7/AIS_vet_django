from django.db import models
from django.utils.translation import gettext_lazy as _

from appointments.models import Appointment
from pets.models import Pet
from users.models import User


class Visit(models.Model):
    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name="visit",
        verbose_name=_("Связанная запись на приём"),
        help_text=_("Визит создаётся строго из записи на приём")
    )
    pet = models.ForeignKey(
        Pet,
        on_delete=models.CASCADE,
        related_name="visits",
        verbose_name=_("Питомец")
    )
    vet = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("Ветеринар"),
        help_text=_("Автоматически подтягивается из записи, если не указан")
    )
    visit_date = models.DateTimeField(
        verbose_name=_("Дата и время визита"),
        help_text=_("Обычно совпадает с временем записи")
    )

    complaint  = models.TextField(blank=True, verbose_name=_("Жалобы владельца"))
    anamnesis  = models.TextField(blank=True, verbose_name=_("Анамнез"))
    diagnosis  = models.TextField(blank=True, verbose_name=_("Диагноз"))
    notes      = models.TextField(blank=True, verbose_name=_("Дополнительные заметки врача"))

    next_visit_date = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Рекомендуемая дата следующего визита")
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Создано"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Обновлено"))
    is_deleted = models.BooleanField(default=False, verbose_name=_("Логически удалено"))

    class Meta:
        verbose_name = _("Визит")
        verbose_name_plural = _("Визиты")
        ordering = ["-visit_date"]
        indexes = [
            models.Index(fields=["visit_date"]),
            models.Index(fields=["appointment"]),
        ]

    def __str__(self):
        pet_name = self.pet.name if self.pet else "—"
        return f"Визит {pet_name} — {self.visit_date:%Y-%m-%d %H:%M}"

    def save(self, *args, **kwargs):
        if not self.pk:  # только при создании
            if self.appointment:
                self.pet = self.pet or self.appointment.pet
                self.vet = self.vet or self.appointment.vet
                self.visit_date = self.visit_date or self.appointment.scheduled_from

        super().save(*args, **kwargs)

    # Методы из описания

    def start_visit(self):
        """Помечает визит как начатый"""
        if self.appointment and self.appointment.status == "scheduled":
            self.appointment.status = "checked_in"
            self.appointment.save(update_fields=["status"])
        self.save(update_fields=["updated_at"])

    def close_visit(self):
        """Завершает визит"""
        if self.appointment:
            self.appointment.status = "completed"
            self.appointment.save(update_fields=["status"])
        self.save(update_fields=["updated_at"])

    def add_entry(self, entry_type: str, text: str):
        """Добавляет новую запись в медицинскую карту визита"""
        from medical_cards.models import MedicalCardEntry
        return MedicalCardEntry.objects.create(
            visit=self,
            author=self.vet,
            entry_type=entry_type,
            entry_text=text.strip(),
        )

    def get_entries(self):
        """Все записи медицинской карты этого визита"""
        from medical_cards.models import MedicalCardEntry
        return MedicalCardEntry.objects.filter(visit=self, is_deleted=False).order_by("entry_date")