# Guestbook Solutions (Django + FastAPI)

Три готовых варианта без фронта (только ручки API):

1. **django_guestbook** — Django 5 + SQLite (синхронный ORM)
2. **fastapi_aiosqlite** — FastAPI + aiosqlite (SQLite, async)
3. **fastapi_aiopg** — FastAPI + aiopg (PostgreSQL, async)

В каждом есть `README.md` с установкой и запуском, а также `requirements.txt`.

Общие ручки:
- `GET /reviews` — получить список отзывов
- `POST /reviews` — добавить (если установлен токен, нужен заголовок `X-API-Key`)
