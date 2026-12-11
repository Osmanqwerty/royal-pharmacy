# Royal Pharmacy — Система подбора и учета препаратов

Проект для аптеки тайских препаратов в Астане. Реализован в виде модульного монолита с разделением на слои: конфигурация, подключение к БД, репозитории, бизнес-логика, Pydantic-схемы, REST API, CLI-интерфейс и PyQt6-клиент.

## Структура проекта

```text
royal-pharmacy/
├── app/
│   ├── __init__.py
│   ├── main.py              # Точка входа FastAPI и глобальные обработчики ошибок
│   ├── config.py            # Чтение настроек из .env и константы
│   ├── db.py                # Подключение к PostgreSQL и контекстный менеджер
│   ├── models/              # Слой репозиториев (SQL-запросы к PostgreSQL)
│   │   ├── __init__.py
│   │   └── repositories.py
│   ├── schemas/             # Pydantic-схемы валидации запросов и ответов
│   │   ├── __init__.py
│   │   └── pharmacy.py
│   ├── routers/             # Эндпоинты REST API и зависимости авторизации
│   │   ├── __init__.py
│   │   ├── dependencies.py
│   │   ├── auth.py
│   │   └── pharmacy.py
│   ├── services/            # Бизнес-логика и доменные исключения
│   │   ├── __init__.py
│   │   ├── exceptions.py
│   │   └── pharmacy_service.py
│   └── utils/               # Хэширование паролей и генерация токенов
│       ├── __init__.py
│       └── security.py
├── scripts/
│   ├── __init__.py
│   └── cli.py               # Консольный интерфейс
├── frontend/
│   └── desktop_app.py       # Десктопное приложение на PyQt6
├── tests/
│   ├── __init__.py
│   └── test_security_and_schemas.py
├── .env.example             # Шаблон переменных окружения
├── .gitignore
├── requirements.txt
└── README.md
```

## Быстрый старт

1. Создайте `.env` на основе `.env.example` и укажите ваш пароль от PostgreSQL (`DB_PASSWORD`).
2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
3. Запустите FastAPI-сервер:
   ```bash
   uvicorn app.main:app --reload
   ```
4. Запустите десктопный интерфейс:
   ```bash
   python frontend/desktop_app.py
   ```
5. Или запустите консольную версию:
   ```bash
   python scripts/cli.py
   ```
