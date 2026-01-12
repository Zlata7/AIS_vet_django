from django.db import models


class Client(models.Model):
    full_name = models.CharField(
        max_length=255,
        verbose_name="ФИО владельца"
    )
    phone = models.CharField(
        max_length=32,
        unique=True,
        verbose_name="Телефон"
    )
    email = models.EmailField(
        blank=True,
        null=True,
        unique=True,
        verbose_name="Электронная почта"
    )
    address = models.TextField(
        blank=True,
        verbose_name="Адрес"
    )
    notes = models.TextField(
        blank=True,
        verbose_name="Заметки"
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создан")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлён")
    is_deleted = models.BooleanField(default=False, verbose_name="Логически удалён")

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
        ordering = ["full_name"]
        indexes = [
            models.Index(fields=["phone"]),
            models.Index(fields=["is_deleted"]),
        ]

    def __str__(self):
        return self.full_name

    # Методы из описания
    def get_pets(self):
        """Все питомцы клиента (активные)"""
        return self.pets.filter(is_deleted=False)

    def create_client(self, data: dict):
        """Пример метода создания — в реальности обычно используют формы"""
        for key, value in data.items():
            setattr(self, key, value)
        self.save()
        return self

    def update_client(self, data: dict):
        """Обновление через словарь"""
        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.save()