from celery import shared_task
from django.utils import timezone
from .models import Habit
from .telegram import send_telegram_message


@shared_task
def send_habit_reminders():
    """
    Проверяет привычки и отправляет напоминания в Telegram,
    если пришло время их выполнять.
    """
    now = timezone.localtime(timezone.now())

    # Ищем привычки, время которых совпадает с текущим часом и минутой
    # И у пользователя которых привязан chat_id
    habits = Habit.objects.filter(
        time__hour=now.hour,
        time__minute=now.minute,
        user__chat_id__isnull=False
    )

    count = 0
    for habit in habits:
        # Формируем текст сообщения
        text = f"🔔 Напоминание: {habit.action} в {habit.place}."
        if habit.reward:
            text += f"\n🎁 Вознаграждение: {habit.reward}"
        elif habit.linked_habit:
            text += f"\n✨ Приятная привычка: {habit.linked_habit.action}"

        # Отправляем
        if send_telegram_message(habit.user.chat_id, text):
            count += 1

    return f"Отправлено напоминаний: {count}"
