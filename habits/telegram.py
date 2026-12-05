import os
import requests
from django.conf import settings


def send_telegram_message(chat_id: str, text: str) -> bool:
    """
    Отправляет сообщение в Telegram.
    Поддерживает работу через прокси (если указан в .env).
    """
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    proxy_url = os.getenv("TELEGRAM_PROXY")

    if not token:
        print("Ошибка: Токен Telegram не найден в .env")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }

    # Настройка прокси, если он указан
    proxies = None
    if proxy_url:
        proxies = {"http": proxy_url, "https": proxy_url}

    try:
        response = requests.post(url, json=payload, proxies=proxies, timeout=10)

        # Если Telegram вернул ошибку (например, 400), выводим её текст
        if not response.ok:
            print(f"Ответ от Telegram (ошибка): {response.text}")

        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при отправке сообщения в Telegram: {e}")
        return False
