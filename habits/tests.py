from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit
from habits.tasks import send_habit_reminders, send_telegram_message
from users.models import User


class HabitTestCase(APITestCase):
    def setUp(self):
        # Создаем пользователя
        self.user = User.objects.create_user(
            username="testuser", password="testpassword123", email="test@example.com"
        )
        # Аутентифицируем клиент
        self.client.force_authenticate(user=self.user)

        # Создаем тестовую привычку
        self.habit = Habit.objects.create(
            user=self.user,
            place="Дом",
            time="12:00:00",
            action="Выпить воды",
            is_pleasant=False,
            periodicity=1,
            time_to_complete=60,
            is_public=True,
        )
        self.url = reverse("habit-list")  # URL для списка привычек

    def test_create_habit(self):
        """Тест создания привычки"""
        data = {
            "place": "Спортзал",
            "time": "18:00:00",
            "action": "Сделать зарядку",
            "periodicity": 1,
            "time_to_complete": 60,
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 2)

    def test_list_habits(self):
        """Тест получения списка привычек"""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)  # Проверка пагинации

    def test_update_habit(self):
        """Тест обновления привычки"""
        url = reverse("habit-detail", args=[self.habit.id])
        data = {"action": "Выпить много воды"}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.action, "Выпить много воды")

    def test_delete_habit(self):
        """Тест удаления привычки"""
        url = reverse("habit-detail", args=[self.habit.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Habit.objects.count(), 0)

    def test_validator_time_to_complete(self):
        """Тест валидатора: время выполнения не больше 120 секунд"""
        data = {
            "place": "Дом",
            "time": "12:00:00",
            "action": "Долгая привычка",
            "periodicity": 1,
            "time_to_complete": 150,  # Больше 120
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_public_habits_list(self):
        """Тест получения списка публичных привычек"""
        url = reverse("public-habits")
        # Создаем приватную привычку (не должна попасть в список)
        Habit.objects.create(
            user=self.user,
            place="Дом",
            time="13:00:00",
            action="Секрет",
            periodicity=1,
            time_to_complete=60,
            is_public=False,
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_bind_telegram(self):
        """Тест привязки chat_id к пользователю"""
        url = reverse("bind-telegram")
        data = {"chat_id": "123456789"}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.chat_id, "123456789")

    @patch("habits.telegram.requests.post")
    def test_telegram_send_message(self, mock_post):
        """Тест функции отправки сообщения в Телеграм (с заглушкой)"""
        # Настраиваем заглушку, чтобы она возвращала успешный ответ
        mock_post.return_value.ok = True

        result = send_telegram_message("123456789", "Тестовое сообщение")
        self.assertTrue(result)
        self.assertTrue(mock_post.called)

    @patch("habits.tasks.send_telegram_message")
    def test_send_habit_reminders_task(self, mock_send_telegram):
        """Тест Celery-задачи на отправку напоминаний"""
        # Обновляем время привычки, чтобы она точно попала в выборку
        now = timezone.localtime(timezone.now())
        self.habit.time = now.time()
        self.user.chat_id = "123456789"
        self.user.save()
        self.habit.save()

        # Заглушка возвращает True (якобы сообщение отправлено)
        mock_send_telegram.return_value = True

        # Запускаем задачу напрямую (без Celery)
        result = send_habit_reminders()

        self.assertEqual(result, "Отправлено напоминаний: 1")
        self.assertTrue(mock_send_telegram.called)
