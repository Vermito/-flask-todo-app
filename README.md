# ✅ Todo App — Flask

Полнофункциональное веб-приложение для управления задачами (todo-list) на **Flask**: категории, приоритеты, дедлайны, поиск/фильтрация, аутентификация пользователей и адаптивный UI со светлой/тёмной темой.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-000000)
![License](https://img.shields.io/badge/license-MIT-green)

## 📸 Скриншоты

> Замените на реальные скриншоты после первого запуска.

| Список задач | Тёмная тема | Форма задачи |
|---|---|---|
| ![Список задач](docs/screenshots/tasks-list.png) | ![Тёмная тема](docs/screenshots/dark-theme.png) | ![Форма задачи](docs/screenshots/task-form.png) |

## ✨ Возможности

- **CRUD задач** — создание, просмотр, редактирование, удаление, отметка «выполнено» одним кликом.
- **Категории/теги** — пользователь создаёт свои категории с цветовой меткой.
- **Приоритеты** — низкий / средний / высокий, с цветовыми бейджами.
- **Дедлайны** — сортировка задач по сроку, индикация просроченных задач.
- **Поиск и фильтрация** — по тексту, статусу, категории и приоритету одновременно, с пагинацией.
- **Аутентификация** — регистрация, вход, выход через Flask-Login; у каждого пользователя только свои задачи и категории.
- **Flash-сообщения** — уведомления об успехе/ошибке для всех действий.
- **Адаптивный UI** — Bootstrap 5 + Bootstrap Icons, переключатель светлой/тёмной темы (сохраняется в браузере).

## 🛠 Технологический стек

| Категория | Технология |
|---|---|
| Backend | Flask 3, Blueprints (модульная структура) |
| ORM / миграции | SQLAlchemy, Flask-Migrate (Alembic) |
| База данных | SQLite (разработка), легко заменить на PostgreSQL |
| Аутентификация | Flask-Login |
| Формы / валидация | Flask-WTF, WTForms |
| Шаблоны | Jinja2 (наследование через `base.html`) |
| UI | Bootstrap 5.3, Bootstrap Icons |
| Продакшн-сервер | Gunicorn |
| Контейнеризация | Docker (multi-stage), Docker Compose |

## 📁 Структура проекта

```
flask_todo_app/
├── app/
│   ├── __init__.py            # Фабрика приложения (create_app), регистрация blueprint'ов
│   ├── extensions.py          # Инициализация db, migrate, login_manager, csrf
│   ├── models.py               # Модели: User, Category, Task, enum Priority
│   │
│   ├── auth/                   # Blueprint аутентификации
│   │   ├── __init__.py
│   │   ├── forms.py            # LoginForm, RegistrationForm
│   │   └── routes.py           # /auth/register, /auth/login, /auth/logout
│   │
│   ├── tasks/                   # Blueprint задач (ядро приложения)
│   │   ├── __init__.py
│   │   ├── forms.py            # TaskForm, CategoryForm
│   │   └── routes.py           # CRUD задач, toggle done, CRUD категорий, поиск/фильтры
│   │
│   ├── main/                    # Blueprint публичных страниц
│   │   ├── __init__.py
│   │   └── routes.py           # Главная страница (лендинг)
│   │
│   ├── templates/
│   │   ├── base.html            # Базовый layout: навбар, флеш-сообщения, переключатель темы
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── tasks/
│   │   │   ├── index.html       # Список задач с фильтрами и пагинацией
│   │   │   ├── form.html        # Форма создания/редактирования задачи
│   │   │   ├── categories.html  # Управление категориями
│   │   │   └── _task_card.html  # Партиал карточки задачи
│   │   ├── main/
│   │   │   └── index.html       # Лендинг
│   │   └── errors/
│   │       ├── 404.html
│   │       └── 500.html
│   │
│   └── static/
│       ├── css/style.css        # Кастомные стили поверх Bootstrap
│       ├── js/theme.js          # Логика переключения светлой/тёмной темы
│       └── img/                 # Изображения (пусто по умолчанию)
│
├── migrations/                  # Alembic-миграции (Flask-Migrate)
├── instance/                     # SQLite БД (создаётся автоматически, не в git)
│
├── config.py                     # Классы конфигурации: Development/Production/Testing
├── run.py                        # Точка входа для разработки (python run.py)
├── wsgi.py                       # Точка входа для продакшн WSGI-серверов (gunicorn)
│
├── requirements.txt
├── .env.example                  # Шаблон переменных окружения
├── .gitignore
├── .dockerignore
├── Dockerfile                    # Multi-stage сборка + gunicorn
├── docker-compose.yml
├── LICENSE
└── README.md
```

## 🚀 Установка и запуск (локально, Windows / PyCharm)

### 1. Клонируйте репозиторий и откройте в PyCharm

```powershell
git clone <url-вашего-репозитория>
cd flask_todo_app
```

### 2. Создайте виртуальное окружение

В PyCharm: `File → Settings → Project → Python Interpreter → Add Interpreter → Virtualenv`,
либо через PowerShell:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

> Если PowerShell блокирует активацию скрипта, выполните один раз:
> `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

### 3. Установите зависимости

```powershell
pip install -r requirements.txt
```

### 4. Настройте переменные окружения

```powershell
Copy-Item .env.example .env
```

Откройте `.env` и задайте свой `SECRET_KEY` (например, сгенерировав его так):

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Примените миграции базы данных

```powershell
$env:FLASK_APP = "run.py"
flask db upgrade
```

При первом запуске это создаст SQLite-базу в `instance/app.db` со всеми таблицами.
Если вы измените модели в `app/models.py`, создавайте новую миграцию так:

```powershell
flask db migrate -m "Описание изменений"
flask db upgrade
```

### 6. Запустите приложение

```powershell
python run.py
```

Приложение будет доступно на **http://127.0.0.1:5000**.

## 🐳 Запуск через Docker

```bash
docker compose up --build
```

Приложение будет доступно на **http://localhost:8000** (продакшн-режим, через gunicorn).
Перед первым запуском в контейнере также нужно применить миграции:

```bash
docker compose exec web flask db upgrade
```

## 🧪 Быстрая проверка

1. Откройте главную страницу → «Начать бесплатно» → зарегистрируйтесь.
2. Создайте пару категорий (например, «Работа», «Учёба») на странице «Категории».
3. Создайте задачу с приоритетом и дедлайном.
4. Проверьте поиск, фильтры по статусу/категории/приоритету и сортировку по сроку.
5. Отметьте задачу выполненной, отредактируйте, удалите.
6. Переключите тему кнопкой в навбаре — выбор сохранится при перезагрузке страницы.

## 📌 Возможные улучшения

- Экспорт задач в CSV/ICS (календарь).
- Повторяющиеся задачи.
- Уведомления о приближающихся дедлайнах (email/webpush).
- REST API (Flask-RESTX / Flask-Smorest) для мобильного клиента.
- Юнит- и интеграционные тесты (pytest + pytest-flask).

## 📄 Лицензия

Проект распространяется под лицензией [MIT](LICENSE).
