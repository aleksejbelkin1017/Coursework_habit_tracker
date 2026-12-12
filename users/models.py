from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Кастомная модель пользователя.
    Наследуется от AbstractUser, чтобы сохранить всю стандартную логику Django (пароли, права).
    """
    # Поле для хранения ID чата в Telegram (нужно для отправки уведомлений)
    chat_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="Telegram chat ID"
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.username
