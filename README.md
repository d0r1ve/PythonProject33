# Кухни мира — Платформа рецептов

Веб-приложение по регламенту компетенции «Веб-технологии»
(Модуль Б: Django 5.1.7 + MySQL 3 НФ + Админ-панель + Channels;
Модуль В: SPA на Vue 3 + Vite в каталоге `source/`).

## 1. Быстрый запуск одной командой (Единая точка входа)

В корне репозитория предусмотрен скрипт `run.py`:

    python run.py

Скрипт автоматически:
1. Выбирает Python из `.venv` (или системный) и проверяет зависимости;
2. Создаёт локальный `.env` (`USE_SQLITE=1`, `DJANGO_DEBUG=True`) и `source/.env`;
3. Ставит `npm install` в `source/` при первом запуске и делает `migrate`;
4. Запускает бэкенд (Daphne/ASGI) на `:8000` и Vite dev-сервер на `:5173`;
5. Чисто останавливает оба процесса по `Ctrl+C`.

Флаги CLI:
- `python run.py --build` — собирает клиент (`npm run build`) и поднимает только Django;
- `python run.py --test` — запускает автотесты бэкенда и проверку сборки SPA.

## 2. Ручной запуск серверной части (Backend)

1. Создайте виртуальное окружение и установите зависимости:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

2. Скопируйте `.env.example` в `.env` (MySQL по умолчанию, или `USE_SQLITE=1`).
3. Выполните миграции (администратор `admin@champ2026.lan` / `champ2026`):

    cd backend
    python manage.py migrate

4. Запустите ASGI-сервер:

    python manage.py runserver 127.0.0.1:8000

## 3. Ручной запуск клиентской части (SPA в `source/`)

    cd source
    npm install
    npm run dev

## 4. Автотесты

    cd backend
    USE_SQLITE_FOR_TESTS=1 python manage.py test tests
