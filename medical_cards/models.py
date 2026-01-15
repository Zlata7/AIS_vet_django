from django.db import models
from django.utils.translation import gettext_lazy as _

from visits.models import Visit
from users.models import User


class MedicalCardEntry(models.Model):
    """
    Элемент медицинской карты (запись о диагнозе, процедуре, назначении и т.д.)
    Привязан строго к одному визиту (композиция).
    """

    ENTRY_TYPE_CHOICES = (
        ('diagnosis',   _('Диагноз')),
        ('lab_sample',  _('Взятие материала')),
        ('lab_result',  _('Результат анализа')),
        ('procedure',   _('Выполненная процедура')),
        ('prescription',_('Назначение / рецепт')),
        ('vaccine',     _('Вакцинация')),
        ('note',        _('Заметка / рекомендация')),
    )

    visit = models.ForeignKey(
        Visit,
        on_delete=models.CASCADE,
        related_name='medical_entries',
        verbose_name=_("Визит"),
        help_text=_("Все записи группируются именно по визиту")
    )

    author = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name=_("Автор записи"),
        help_text=_("Ветеринар, который внёс запись")
    )

    entry_type = models.CharField(
        max_length=30,
        choices=ENTRY_TYPE_CHOICES,
        verbose_name=_("Тип записи")
    )

    entry_text = models.TextField(
        verbose_name=_("Содержание записи"),
        help_text=_("Диагноз, результат анализа, назначения, заметки и т.д.")
    )

    entry_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Дата и время внесения записи")
    )

    is_deleted = models.BooleanField(
        default=False,
        verbose_name=_("Логически удалено")
    )

    class Meta:
        verbose_name = _("Запись медицинской карты")
        verbose_name_plural = _("Записи медицинской карты")
        ordering = ['entry_date']
        indexes = [
            models.Index(fields=['visit', 'entry_date']),
            models.Index(fields=['entry_type']),
            models.Index(fields=['is_deleted']),
        ]

    def __str__(self):
        type_display = dict(self.ENTRY_TYPE_CHOICES).get(self.entry_type, self.entry_type)
        date_str = self.entry_date.strftime("%Y-%m-%d %H:%M")
        author_str = self.author.full_name if self.author else "—"
        return f"{type_display} — {date_str} ({author_str})"

    # Методы из описания (базовая реализация)

    @classmethod
    def add_card(cls, data: dict):
        """
        Классовый метод создания новой записи.
        В реальности обычно используют формы / сериализаторы.
        """
        required_fields = ['visit', 'entry_type', 'entry_text']
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Отсутствует обязательное поле: {field}")

        entry = cls(**data)
        entry.save()
        return entry

    def update_card(self, data: dict):
        """
        Обновление записи по словарю.
        """
        updatable_fields = ['entry_type', 'entry_text', 'is_deleted']

        for key, value in data.items():
            if key in updatable_fields and hasattr(self, key):
                setattr(self, key, value)

        self.save(update_fields=['updated_at'] + list(data.keys() & updatable_fields))

    def get_formatted(self) -> str:
        """
        Форматированное текстовое представление записи (для печати, выписки, отчёта).
        """
        type_display = dict(self.ENTRY_TYPE_CHOICES).get(self.entry_type, self.entry_type)
        author_name = self.author.full_name if self.author else "Система"

        lines = [
            f"Тип записи: {type_display}",
            f"Дата: {self.entry_date.strftime('%Y-%m-%d %H:%M')}",
            f"Автор: {author_name}",
            "-" * 40,
            self.entry_text.strip(),
            "-" * 40,
        ]

        return "\n".join(lines)