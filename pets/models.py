from django.db import models
from django.utils import timezone

from clients.models import Client

class Pet(models.Model):
    GENDER_CHOICES = (
        ("male", "Мужской"),
        ("female", "Женский"),
        ("unknown", "Неизвестно"),
    )

    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="pets",
        verbose_name="Владелец"
    )
    name = models.CharField(max_length=100, verbose_name="Кличка")
    species = models.CharField(max_length=100, verbose_name="Вид")
    breed = models.CharField(max_length=150, blank=True, verbose_name="Порода")
    gender = models.CharField(
        max_length=20,
        choices=GENDER_CHOICES,
        default="unknown",
        verbose_name="Пол"
    )
    birth_date = models.DateField(null=True, blank=True, verbose_name="Дата рождения")
    color = models.CharField(max_length=100, blank=True, verbose_name="Окрас")
    chip_number = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        unique=True,
        verbose_name="Номер чипа"
    )
    medical_notes = models.TextField(
        blank=True,
        verbose_name="Постоянные медицинские заметки (аллергии, хронические болезни...)"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False, verbose_name="Логически удалён")

    class Meta:
        verbose_name = "Питомец"
        verbose_name_plural = "Питомцы"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["client"]),
            models.Index(fields=["chip_number"]),
            models.Index(fields=["is_deleted"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.species}) — {self.client}"

    # Методы из описания
    def register_pet(self, data: dict):
        """Пример — в реальности используют формы / сериализаторы"""
        for key, value in data.items():
            setattr(self, key, value)
        self.save()
        return self

    def update_pet(self, data: dict):
        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.save()

    def transfer_ownership(self, new_client: Client):
        """Смена владельца"""
        self.client = new_client
        self.save(update_fields=["client", "updated_at"])

    def get_medical_history(self):  # ← 4 пробела перед def
        from visits.models import Visit
        return Visit.objects.filter(pet=self).order_by("-visit_date")

    @property
    def approximate_age(self):
        """Примерный возраст в годах"""
        if self.birth_date:
            return (timezone.now().date() - self.birth_date).days // 365
        return None