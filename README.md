# Habit Tracker

Трекер привычек — Django REST API с JWT-авторизацией, Swagger, уведомлениями в Telegram и периодическими задачами Celery.

## Стек

- Django 6.1 + Django REST Framework + SimpleJWT
- PostgreSQL 16 (драйвер `psycopg[binary]`)
- Redis 7 + Celery 5 + Celery Beat
- Nginx (reverse proxy + статика)
- Docker, Docker Compose
- GitHub Actions (CI/CD)
- Yandex Cloud VM

## Запуск локально одной командой

1. Создайте `.env` в корне проекта (шаблон — `.env.template`):

   ```bash
   cp .env.template .env
   ```

   Минимально для запуска в Docker достаточно:

   ```env
   SECRET_KEY=local-secret-key
   TELEGRAM_BOT_TOKEN=your_token_here
   TELEGRAM_PROXY=
   DB_NAME=habits
   DB_USER=habits
   DB_PASSWORD=habits
   DB_HOST=db
   DB_PORT=5432
   REDIS_URL=redis://redis:6379/0
   ```

2. Запустите все сервисы:

   ```bash
   docker compose up -d --build
   ```

3. Приложение будет доступно:

   - Swagger: http://localhost/swagger/
   - Админка: http://localhost/admin/

4. Остановить:

   ```bash
   docker compose down
   ```

   С флагом `-v` удаляются volumes с БД.

### Сервисы в `docker-compose.yml`

| Сервис | Назначение | Порт |
|--------|------------|------|
| `db` | PostgreSQL 16 | внутренний 5432 |
| `redis` | Redis 7 | внутренний 6379 |
| `web` | Django + Gunicorn | внутренний 8000 |
| `celery` | Воркер Celery | — |
| `celery-beat` | Планировщик Celery Beat | — |
| `nginx` | Reverse proxy + статика | внешний 80 |

Наружу проброшен только Nginx (80). Остальные сервисы доступны только внутри Docker-сети через `expose`. Для БД и статики используются именованные volumes `postgres_data` и `static_volume`.

## Локальная разработка без Docker

1. Установите зависимости (Poetry):

   ```bash
   poetry install
   ```

2. Поднимите PostgreSQL и Redis (например, через Docker):

   ```bash
   docker run -d --name local-postgres -e POSTGRES_DB=habits -e POSTGRES_USER=habits -e POSTGRES_PASSWORD=habits -p 5433:5432 postgres:16
   docker run -d --name local-redis -p 6379:6379 redis:7-alpine
   ```

3. В `.env` укажите `DB_HOST=localhost`, `DB_PORT=5433`, `REDIS_URL=redis://localhost:6379/0`.

4. Примените миграции и запустите сервер:

   ```bash
   poetry run python manage.py migrate
   poetry run python manage.py runserver
   ```

## Тесты и линтинг

```bash
poetry run python manage.py test
poetry run flake8 .
poetry run black --check .
poetry run isort --check-only .
```

Конфигурация линтеров: `.flake8`, секции `[tool.black]` и `[tool.isort]` в `pyproject.toml`.

## CI/CD (GitHub Actions)

Файл workflow: `.github/workflows/ci.yml`.

При каждом push в `develop` или `feature/docker-cicd-deploy` и при PR в `develop` запускается пайплайн:

1. **lint** — `flake8`, `black --check`, `isort --check-only`.
2. **test** — поднимаются сервисы PostgreSQL и Redis, выполняются миграции и тесты Django.
3. **build** — собирается Docker-образ (без пуша в реестр).
4. **deploy** — только при `push` и только после успешного `build`: SSH-подключение к серверу, `git pull`, `docker compose up -d --build`.

Если любой предыдущий job падает, последующие не запускаются (используется `needs`).

## Деплой на удалённый сервер

### Подготовка сервера (Yandex Cloud, Ubuntu 24.04)

1. Установите Docker и Docker Compose:

   ```bash
   sudo apt-get update && sudo apt-get install -y ca-certificates curl gnupg git
   sudo install -m 0755 -d /etc/apt/keyrings
   curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
   sudo chmod a+r /etc/apt/keyrings/docker.gpg
   echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
   sudo apt-get update && sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
   sudo usermod -aG docker $USER
   ```

2. Разрешите входящий трафик на порт 80 (группа безопасности Yandex Cloud должна разрешать `0.0.0.0/0:80/tcp`).

3. Клонируйте репозиторий:

   ```bash
   git clone -b feature/docker-cicd-deploy https://github.com/aleksejbelkin1017/Coursework_habit_tracker.git ~/habit-tracker
   ```

4. Создайте `.env` в `~/habit-tracker` (аналогично локальному, `DB_HOST=db`, `DB_PORT=5432`).

### GitHub Secrets

В настройках репозитория (**Settings → Secrets and variables → Actions**) добавьте:

| Secret | Значение |
|--------|----------|
| `SERVER_IP` | публичный IPv4 сервера |
| `SSH_USER` | `ubuntu` |
| `SSH_KEY` | приватный SSH-ключ деплоя (ed25519, целиком вместе с `-----BEGIN/END-----`) |

Публичная часть этого ключа должна быть в `~/.ssh/authorized_keys` пользователя `ubuntu` на сервере.

### Автодеплой

После `git push` в ветку `feature/docker-cicd-deploy` (или `develop`) workflow автоматически:
- прогоняет линтеры и тесты,
- собирает образ,
- заходит по SSH на сервер и перезапускает стек (`docker compose up -d --build`).

Проверка после деплоя:

```bash
curl -I http://<SERVER_IP>/swagger/
```

Должен вернуться `HTTP/1.1 200 OK`.

## Переменные окружения

| Переменная | Описание |
|------------|----------|
| `SECRET_KEY` | секретный ключ Django |
| `TELEGRAM_BOT_TOKEN` | токен Telegram-бота |
| `TELEGRAM_PROXY` | прокси для запросов к Telegram (опционально) |
| `DB_NAME` | имя БД PostgreSQL |
| `DB_USER` | пользователь БД |
| `DB_PASSWORD` | пароль БД |
| `DB_HOST` | хост БД (`db` в Docker, `localhost` локально) |
| `DB_PORT` | порт БД (`5432` в Docker, `5433` локально при пробросе) |
| `REDIS_URL` | URL Redis (`redis://redis:6379/0` в Docker) |