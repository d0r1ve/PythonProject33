# Кухни мира — Платформа рецептов

Веб-приложение по регламенту компетенции «Веб-технологии»
(Модуль Б: Django 5.1.7 + MySQL 3 НФ + Админ-панель + Channels;
Модуль В: SPA на Vue 3 + Vite в каталоге `source/`).

## 1. Инициализация серверной части (Backend)

1. Создайте виртуальное окружение и установите зависимости:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

2. Создайте базу данных MySQL и скопируйте `.env.example` в `.env`:

    cp .env.example .env

   Задайте `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`,
   секретные ключи и `PUBLIC_FRONTEND_URL`.
   Для быстрой локальной отладки без MySQL допускается `USE_SQLITE=1`
   в `.env` (создаётся файл `backend/db.sqlite3`; основной режим — MySQL).

3. Выполните миграции (администратор `admin@champ2026.lan` / `champ2026`
   создаётся автоматически миграцией `accounts.0002_seed_admin`):

    cd backend
    python manage.py migrate
    python manage.py collectstatic --noinput

4. Запуск ASGI-сервера (поддерживает HTTP и WebSocket `/ws/recipes/`):

    daphne -b 0.0.0.0 -p 8000 config.asgi:application

   Для разработки также работает `python manage.py runserver` (через Daphne).

## 2. Сборка и запуск клиентской части (SPA в `source/`)

1. Настройте окружение клиента:

    cd source
    cp .env.example .env

   Укажите ваш логин участника в `VITE_CLIENT_LOGIN`.

2. Установите пакеты и соберите статический бандл в `source/dist`:

    npm install
    npm run build

3. Для разработки с проксированием `/api`, `/media`, `/ws` на порт 8000:

    npm run dev

## 3. Точки подключения шаблона и реквизитов площадки

- `source/index.html` — заголовок документа и шрифт иконок;
- `source/src/styles/tokens.css` — цветовые токены и отступы;
- `source/src/ui/components/AppLogo.vue` — логотип платформы;
- `source/src/ui/components/AppSidebar.vue` — оболочка навигации;
- `source/.env` (`VITE_CLIENT_LOGIN`) — заголовок `Client` для всех API-запросов;
- `.env` в корне — реквизиты MySQL и `API_FORBID_ADMIN_AUTH=True`.

## 4. Автотесты

С подключённой тестовой БД MySQL:

    cd backend
    python manage.py test tests

Локальный прогон в изоляции без MySQL (in-memory SQLite):

    cd backend
    USE_SQLITE_FOR_TESTS=1 python manage.py test tests
