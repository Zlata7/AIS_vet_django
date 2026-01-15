from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Администратор'),
        ('vet',   'Ветеринарный врач'),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='vet',
        verbose_name="Роль"
    )

    full_name = models.CharField(
        max_length=255,
        verbose_name="ФИО",
        blank=True,
        help_text="Фамилия Имя Отчество"
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Телефон"
    )

    email = models.EmailField(
        unique=True,
        verbose_name="Электронная почта",
        help_text="Используется для входа и восстановления доступа"
    )

    is_deleted = models.BooleanField(
        default=False,
        verbose_name="Логически удалён",
        db_index=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Создан"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Обновлён"
    )

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ['full_name', 'username']
        indexes = [
            models.Index(fields=['role']),
            models.Index(fields=['is_deleted']),
        ]

    def __str__(self):
        if self.full_name and self.full_name.strip():
            return self.full_name.strip()
        if self.email:
            return self.email
        return self.username or f"ID {self.id}"

    @property
    def is_admin(self) -> bool:
        return self.role == 'admin'

    @property
    def is_vet(self) -> bool:
        return self.role == 'vet'

    @property
    def is_active_and_not_deleted(self) -> bool:
        return self.is_active and not self.is_deleted

    def deactivate(self):
        """Деактивация учётной записи без физического удаления"""
        self.is_active = False
        self.is_deleted = True
        self.save(update_fields=['is_active', 'is_deleted'])

    def soft_delete(self):
        """Логическое удаление без деактивации"""
        self.is_deleted = True
        self.save(update_fields=['is_deleted'])
