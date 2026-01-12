from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from pets.models import Pet
from users.models import User


class Appointment(models.Model):
    STATUS_CHOICES = (
        ("scheduled", _("Запланировано")),
        ("checked_in", _("Пациент пришёл")),
        ("completed", _("Завершено")),
        ("cancelled", _("Отменено")),
        ("no_show", _("Неявка")),
    )

    pet = models.ForeignKey(
        Pet,
        on_delete=models.CASCADE,
        related_name="appointments",
        verbose_name=_("Питомец")
    )
    vet = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="appointments_as_vet",
        verbose_name=_("Ветеринар"),
        help_text=_("Может быть не назначен на момент создания записи")
    )
    scheduled_from = models.DateTimeField(verbose_name=_("Начало приёма"))
    scheduled_to   = models.DateTimeField(verbose_name=_("Окончание приёма"))
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="scheduled",
        verbose_name=_("Статус записи")
    )
    reason = models.TextField(
        blank=True,
        verbose_name=_("Причина записи / жалоба")
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Создано"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Обновлено"))
    is_deleted = models.BooleanField(default=False, verbose_name=_("Логически удалено"))

    class Meta:
        verbose_name = _("Запись на приём")
        verbose_name_plural = _("Записи на приём")
        ordering = ["-scheduled_from"]
        indexes = [
            models.Index(fields=["status", "scheduled_from"]),
            models.Index(fields=["vet", "scheduled_from"]),
        ]

    def __str__(self):
        vet_str = self.vet.full_name if self.vet else "не назначен"
        return f"{self.pet.name} → {vet_str} ({self.scheduled_from:%Y-%m-%d %H:%M})"

    def clean(self):
        if self.scheduled_to <= self.scheduled_from:
            raise ValidationError(_("Время окончания должно быть позже начала"))

    # Методы из описания (базовая реализация)

    def create_appointment(self, data: dict):
        """Пример — в реальности обычно используют формы / сериализаторы"""
        for key, value in data.items():
            setattr(self, key, value)
        self.save()
        return self

    def update_appointment(self, data: dict):
        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.save()

    def cancel(self, reason: str = ""):
        self.status = "cancelled"
        self.reason = reason.strip() or self.reason
        self.save(update_fields=["status", "reason", "updated_at"])

    def check_availability(self) -> bool:
        """
        Проверяет, нет ли пересечения с другими записями того же врача в этот интервал.
        Возвращает True — слот свободен.
        """
        if not self.vet:
            return True  # врач не назначен → формально свободно

        overlapping = Appointment.objects.filter(
            vet=self.vet,
            scheduled_from__lt=self.scheduled_to,
            scheduled_to__gt=self.scheduled_from,
            status__in=["scheduled", "checked_in"],
            is_deleted=False,
        ).exclude(pk=self.pk)

        return not overlapping.exists()