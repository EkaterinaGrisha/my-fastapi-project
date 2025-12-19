# Froggy FastAPI Microservices 🐸

Проект содержит два микросервиса на FastAPI:  
1. **ToDo-сервис** с поддержкой задач и заметок  
2. **ShortURL-сервис** для сокращения ссылок и отслеживания кликов  

Оба сервиса используют **SQLite** для хранения данных и Docker для контейнеризации с сохранением данных через **именованные тома**.

---

## Структура проекта

```

my-fastapi-project/
├── todo_app/
│   ├── main.py          # FastAPI приложение ToDo
│   ├── Dockerfile       # Dockerfile для сборки образа
│   ├── requirements.txt # зависимости
│   └── static/          # изображения и UI элементы
├── shorturl_app/
│   ├── main.py          # FastAPI приложение ShortURL
│   ├── Dockerfile       # Dockerfile для сборки образа
│   └── requirements.txt
└── README.md

````

---

## Функционал

### ToDo-сервис

Эндпоинты:

- `POST /items` — создание задачи (title, description?, completed=false)  
- `GET /items` — список всех задач  
- `GET /items/{item_id}` — получить задачу по ID  
- `PUT /items/{item_id}` — обновить задачу по ID  
- `DELETE /items/{item_id}` — удалить задачу  
- `POST /notes` — создание заметки  
- `GET /notes` — список заметок  
- `DELETE /notes/{note_id}` — удалить заметку  

**UI:** простая веб-страница с Bootstrap, где можно управлять задачами и заметками.  

---

### ShortURL-сервис

Эндпоинты:

- `POST /shorten` — создать короткую ссылку (JSON: `{ "url": "..." }`)  
- `GET /{short_id}` — перенаправление на полный URL  
- `GET /stats/{short_id}` — статистика кликов по ссылке  

**UI:** веб-страница с полем для ввода длинной ссылки и кнопкой "GO", отображается короткая ссылка и количество кликов.  

---

## Запуск локально

### Через Python

1. Перейти в директорию сервиса (`todo_app` или `shorturl_app`)  
2. Установить зависимости:

```bash
pip install -r requirements.txt
````

3. Запустить приложение:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

4. Доступ к FastAPI документации: `http://localhost:8000/docs`
5. Доступ к UI: `http://localhost:8000/`

---

### Через Docker

1. Создать тома для хранения данных:

```bash
docker volume create todo_data
docker volume create shorturl_data
```

2. Сборка образов:

```bash
docker build -t <docker_login>/todo-service:latest todo_app
docker build -t <docker_login>/shorturl-service:latest shorturl_app
```

3. Запуск контейнеров:

```bash
docker run -d -p 8000:80 -v todo_data:/app/data <docker_login>/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data <docker_login>/shorturl-service:latest
```

4. Доступ через браузер (или GitHub Codespaces Preview):

   * ToDo: `http://localhost:8000/`
   * ShortURL: `http://localhost:8001/`

---

## Публикация на Docker Hub

После сборки можно пушить образы:

```bash
docker push <docker_login>/todo-service:latest
docker push <docker_login>/shorturl-service:latest
```

---

## Проверка работы

1. Создать задачи и заметки в ToDo, короткие ссылки в ShortURL
2. Перезапустить контейнеры (`docker restart <container_id>`)
3. Проверить, что данные остались → тома Docker работают корректно

Хочешь, чтобы я это сделал?
```
