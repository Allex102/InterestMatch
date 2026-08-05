# Interest Match

**API для подбора пользователей по интересам.**

Авторизация через JWT-токены (Bearer-токен в заголовке запроса).

## 🚀 Версионирование

- **Текущая версия** : 0.0.1
    ### v 0.0.1
    - **Регистрация и аутентификация** пользователей (JWT access & refresh токены)
    - **Управление профилем** пользователя (чтение, обновление, деактивация)
    - **Управление геолокационными данными** (страны, города, координаты)
    - **Валидация email и телефона** через email-validator и формат E.164
    - **Безопасное хранение паролей** с использованием Argon2
    - **Soft-delete** для всех сущностей (флаг `is_active`)

## 🏗 Архитектура

Проект построен на принципах **Clean Architecture** (Domain-Driven Design) с раздением ответственности:

```
src/
├── domain/          # Предметная область (модели, value objects, domain-сервисы)
├── application/     # Бизнес-логика (use case, интерфейсы, DTO)
├── infrastructure/  # Реализации (Репозитории, БД, внешние сервисы)
└── presentation/    # API (роутеры, схемы, зависимости, обработчики)
```

### Слои

| Слой | Назначение |
|---|---|
| **Domain** | SQLAlchemy ORM-модели, value objects (Email, Phone, Coordinates, Timezone), domain-исключения |
| **Application** | Use case-классы, интерфейсы репозиториев и сервисов, DTO |
| **Infrastructure** | SQLAlchemy-реализации репозиториев, Unit of Work, PasswordService, TokenService |
| **Presentation** | FastAPI-роутеры, Pydantic-схемы (request/response), DI-зависимости, обработчики исключений |

## 📋 API Endpoints
См. Swagger UI: `http://localhost:8000/docs`

## 🛠 Технологии

| Категория             | Стек |
|-----------------------|---|
| **Web-фреймворк**     | FastAPI |
| **ORM**               | SQLAlchemy 2.0 (async) |
| **База данных**       | PostgreSQL 18 |
| **Драйвер БД**        | asyncpg |
| **Миграции**          | Alembic |
| **Аутентификация**    | JWT (python-jose), Argon2 (passlib) |
| **Валидация**         | Pydantic, email-validator |
| **Пакетный менеджер** | uv |
| **Тесты**             | pytest + pytest-asyncio |
| **Код-стайл**         | ruff, black |
| **Контейнеризация**   | Docker / Docker Compose |
| **Deployment(еще в разработке)**        | CI/CD |

p.s. Отсутствуют некоторые модули(mypy, pre-commit) в виду свежести python
3.14 и не совместимости некоторых библиотек с последней версией python

## 📦 Установка и запуск

### Предварительные требования

- Python 3.14
- Docker и Docker Compose
- uv (https://github.com/astral-sh/uv)

### Локальный запуск

```bash
# Установка зависимостей
uv sync

# Настройка окружения
cp .env.example .env   # если есть .env.example

# Запуск миграций
uv run alembic upgrade head

# Запуск сервера
uv run uvicorn interest_match.src.main:app --reload
```

### Запуск через Docker

```bash
# Запуск всех сервисов
make up

# Остановка
make down

# Просмотр логов
make logs

# Применение миграций в Docker
make docker-migrate

# Создание миграции
make docker-makemigration name="migration_name"
```

## 🧪 Тесты

```bash
# Запуск всех тестов
make test

# В Docker
make docker-test
```

## 🔍 Качество кода

```bash
# Проверка кода
make check

# Автоматическое форматирование и исправление
make fix

# В Docker
make docker-lint
make docker-format
```

## 📝 Alembic-миграции

```bash
# Создать миграцию
make makemigration name="add_field"

# Применить все миграции
make migrate

# В Docker
make docker-makemigration name="add_field"
make docker-migrate
```

## 🐚 Дополнительно

```bash
# Python-shell внутри Docker
make docker-shell

# Подключение к PostgreSQL
make db
```

