from django.conf import settings
from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator


class Habit(models.Model):
    """
    Модель полезной или приятной привычки.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
        null=True,
        blank=True
    )
    place = models.CharField(
        max_length=255,
        verbose_name="Место"
    )
    time = models.TimeField(
        verbose_name="Время выполнения"
    )
    action = models.CharField(
        max_length=255,
        verbose_name="Действие"
    )
    is_pleasant = models.BooleanField(
        default=False,
        verbose_name="Признак приятной привычки"
    )
    linked_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Связанная привычка",
        related_name="linked_habits"
    )
    periodicity = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name="Периодичность (в днях)"
    )
    reward = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name="Вознаграждение"
    )
    time_to_complete = models.PositiveSmallIntegerField(
        validators=[MaxValueValidator(120)],
        verbose_name="Время на выполнение (в секундах)"
    )
    is_public = models.BooleanField(
        default=False,
        verbose_name="Признак публичности"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} в {self.time} в {self.place}"