# 🐸 Froggy FastAPI Microservices

Проект содержит два независимых микросервиса на FastAPI, упакованных в Docker-контейнеры. Данные сохраняются в базе **SQLite**, которая вынесена в **Docker Volumes**, что гарантирует их сохранность при перезапуске контейнеров.

---

## 📂 Структура проекта

```text
my-fastapi-project/
├── todo_app/
│   ├── main.py          # Приложение ToDo & Notes
│   ├── Dockerfile       # Сборка образа ToDo
│   ├── requirements.txt # Зависимости (fastapi, uvicorn, etc.)
│   └── froggy_clown.png # Статика для UI
├── shorturl_app/
│   ├── main.py          # Приложение ShortURL (Froggy Links)
│   ├── Dockerfile       # Сборка образа ShortURL
│   └── requirements.txt
├── docker-compose.yml   # Файл для запуска всей системы одной командой
└── README.md

```

---

## 🛠 Функционал сервисов

### 1. ToDo & Notes Service (Порт 8000)

Универсальный планировщик с двумя таблицами в БД.

* **🎯 Дела**: Создание, отслеживание статуса (выполнено/нет) и удаление задач.
* **🧠 Мысли**: Быстрые текстовые заметки.
* **UI**: Веб-интерфейс на Bootstrap с лягушкой.
* **API Docs**: `/docs` (Swagger).

### 2. ShortURL Service — Froggy Links (Порт 8001)

Сервис для сокращения ссылок с аналитикой.

* **Сокращение**: Генерирует уникальный ID для длинных URL.
* **Аналитика**: Считает количество кликов (переходов) по каждой ссылке.
* **Безопасность**: Проверяет наличие протокола (http/https).
* **Статистика**: Доступна по адресу `/stats/{short_id}`.

---

## 🚀 Быстрый запуск (Docker Compose)

Это самый простой способ запустить оба сервиса сразу. В корне проекта выполните:

```bash
docker-compose up -d

```

Система автоматически:

1. Скачает готовые образы с Docker Hub.
2. Создаст именованные тома `todo_data` и `shorturl_data`.
3. Запустит сервисы на портах **8000** и **8001**.

---

## 🐳 Ручной запуск (Docker CLI)

Если вы хотите запустить сервисы по отдельности:

```bash
# Запуск ToDo
docker run -d -p 8000:80 -v todo_data:/app/data ekaterinagrisha/todo-service:latest

# Запуск ShortURL
docker run -d -p 8001:80 -v shorturl_data:/app/data ekaterinagrisha/shorturl-service:latest

```

---

## 💾 Сохранение данных (Persistence)

Данные хранятся в папке `/app/data/` внутри контейнеров, которая примонтирована к томам Docker. Чтобы убедиться в сохранности данных:

1. Добавьте задачу в ToDo.
2. Удалите контейнер: `docker rm -f <container_id>`.
3. Запустите его снова.
4. **Результат**: Ваша задача останется в списке, так как база данных лежит в Volume.

---

## 👩‍💻 Автор

**Ekaterina Grisha**

* Docker Hub: https://hub.docker.com/repositories/ekaterinagrisha?_gl=1*19wgxq5*_gcl_au*MzYwMTU2NzgyLjE3NjYyMzM3NzA.*_ga*MTY3MTczNzYyOC4xNzY2MjMzNzg4*_ga_XJWPQMJYHQ*czE3NjYyNDQyNDUkbzMkZzEkdDE3NjYyNDUxMzYkajYwJGwwJGgw
* GitHub: https://github.com/EkaterinaGrisha
