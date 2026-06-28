FastAPI LLM Proxy Service
Асинхронный бэкенд-сервис на FastAPI для ведения контекстных диалогов с большими языковыми моделями (LLM) через API-маршрутизатор OpenRouter. Проект реализован в соответствии с принципами чистой архитектуры (Clean Architecture) и строгим разделением ответственности по слоям.

Технологический стек
Язык программирования: Python 3.13

Менеджер зависимостей и окружения: uv

Веб-фреймворк: FastAPI (Asyncio)

База данных: SQLite (интеграция через SQLAlchemy 2.0 Asyncio)

Безопасность: Аутентификация на базе JWT-токенов (python-jose), хэширование паролей (passlib + bcrypt)

HTTP-клиент: httpx (для асинхронного взаимодействия с OpenRouter)

Валидация данных: Pydantic v2 (включая pydantic-settings)

Линтинг и форматирование: ruff (код полностью валидирован, checks passed)

Архитектурная структура
Кодовая база проекта строго изолирована по слоям в директории app/:

core/ — Глобальная конфигурация приложения, утилиты безопасности и доменные исключения.

db/ — Инициализация асинхронного движка SQLAlchemy и декларативная база ORM-моделей.

schemas/ — Pydantic-схемы (DTO) для входящей и исходящей валидации данных.

repositories/ — Инкапсуляция CRUD-операций доступа к данным (работа с базой без бизнес-логики).

services/ — Внешние интеграции (HTTP-клиент для OpenRouter).

usecases/ — Чистая бизнес-логика приложения (сценарии авторизации и контекстного чата).

api/ — HTTP-контроллеры (роутеры FastAPI) и фабрики внедрения зависимостей (deps.py).

Инструкция по установке и запуску
Развертывание окружения:
Убедитесь, что у вас установлен менеджер пакетов uv. Синхронизируйте зависимости проекта через терминал командой:
uv sync

Конфигурация переменных окружения:
Создайте в корневом каталоге файл .env следующего содержания:

APP_NAME=llm-p
ENV=local

JWT_SECRET=change_me_super_secret_ilchenko_key
JWT_ALG=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

SQLITE_PATH=./app.db

OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openrouter/auto
OPENROUTER_SITE_URL=https://example.com
OPENROUTER_APP_NAME=llm-fastapi-openrouter

Запуск сервера разработки:
Для корректной сборки путей в среде Windows запустите Uvicorn через вызов Python-модуля командой:
uv run python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

Интерактивная документация:
После запуска локального сервера интерактивная документация API доступна в Swagger UI по адресу: http://127.0.0.1:8000/docs

Демонстрация работы эндпоинтов
Ниже приведены графические подтверждения успешного выполнения сквозного сценария работы сервиса с использованием персонального учебного профиля ilchenko@email.com.

1. Регистрация нового пользователя (POST /auth/register)
   Создание новой учетной записи пользователя в базе данных. Возвращает статус 201 Created.

   Скриншот: ![\screenshots\01_register.png](https://github.com/laerlass/llm-fastapi-proxy/blob/main/screenshots/01_register.png)

2. Аутентификация и получение JWT (POST /auth/login)
   Валидация учетных данных и генерация токера доступа. Возвращает статус 200 OK.

   Скриншот: ![\screenshots\02_login.png](https://github.com/laerlass/llm-fastapi-proxy/blob/main/screenshots/02_login.png)

3. Авторизация сессии в Swagger UI
   Привязка сгенерированного Bearer токена к заголовкам запросов Swagger UI.

   Скриншот: ![\screenshots\03_authorize.png](https://github.com/laerlass/llm-fastapi-proxy/blob/main/screenshots/03_authorize.png)

4. Отправка контекстного запроса к LLM (POST /chat)
   Асинхронное проксирование запроса к API OpenRouter (модель автоматически подбирается через слаг openrouter/auto). Возвращает статус 200 OK.

   Скриншот: ![\screenshots\04_chat_post.png](https://github.com/laerlass/llm-fastapi-proxy/blob/main/screenshots/04_chat_post.png)

5. Получение истории диалога (GET /chat/history)
   Извлечение хронологической цепочки сообщений (контекста) текущего авторизованного пользователя из базы данных. Возвращает статус 200 OK.

   Скриншот: ![\screenshots\05_chat_get_history.png](https://github.com/laerlass/llm-fastapi-proxy/blob/main/screenshots/05_chat_get_history.png)

6. Полная очистка контекста (DELETE /chat/history)
   Каскадное удаление всех сообщений из истории текущего пользователя. Возвращает статус 204 No Content.

   Скриншот: ![\screenshots\06_chat_delete_history.png](https://github.com/laerlass/llm-fastapi-proxy/blob/main/screenshots/06_chat_delete_history.png)
