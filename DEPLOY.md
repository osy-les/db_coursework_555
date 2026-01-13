# Инструкции по деплою проектов

## Вариант 1: Docker Compose (рекомендуется)

Оба проекта можно развернуть с помощью Docker Compose.

### Задание 1: Интеграционная БД

```bash
cd db_coursework_555/task1_integration_db
docker compose up -d --build
docker compose exec app python -m pipeline.ingest --offline
```

Приложение будет доступно на http://localhost:8000

### Задание 2: SQL vs BaaS

```bash
cd db_coursework_555/task2_sql_vs_baas
docker compose up -d --build
docker compose exec db psql -U postgres -d smarthome -f /sql/schema.sql
docker compose exec db psql -U postgres -d smarthome -f /sql/seed.sql
```

Веб-интерфейс будет доступен на http://localhost:8001

---

## Вариант 2: Публикация на хостинге

### Для задания 1 (FastAPI)

#### Вариант 2.1: Railway / Render / Fly.io

1. Создайте аккаунт на одном из сервисов
2. Подключите репозиторий GitHub
3. Укажите путь к проекту: `db_coursework_555/task1_integration_db/app`
4. Настройте переменные окружения:
   - `DATABASE_URL` (если используете внешнюю БД)
5. Укажите команду запуска: `uvicorn main:app --host 0.0.0.0 --port $PORT`

#### Вариант 2.2: Docker на VPS

1. Скопируйте проект на сервер
2. Запустите:
```bash
cd task1_integration_db
docker compose up -d --build
```

### Для задания 2 (FastAPI)

Аналогично заданию 1, но:
- Путь к проекту: `db_coursework_555/task2_sql_vs_baas/web_app`
- Настройте переменные окружения для Back4app (см. `console_app/config.example.env`)

---

## Вариант 3: Docker Compose на VPS

Создайте файл `docker-compose.production.yml` в корне проекта:

```yaml
version: '3.8'

services:
  task1_db:
    image: postgres:16
    environment:
      POSTGRES_DB: integration_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${TASK1_DB_PASSWORD}
    volumes:
      - task1_pgdata:/var/lib/postgresql/data
    restart: unless-stopped

  task1_app:
    build: ./db_coursework_555/task1_integration_db/app
    environment:
      DATABASE_URL: postgresql+psycopg://postgres:${TASK1_DB_PASSWORD}@task1_db:5432/integration_db
    ports:
      - "8000:8000"
    depends_on:
      - task1_db
    volumes:
      - ./db_coursework_555/task1_integration_db/data:/code/data
      - ./db_coursework_555/task1_integration_db/sql:/code/sql
      - ./db_coursework_555/task1_integration_db/pipeline:/code/pipeline
    restart: unless-stopped

  task2_db:
    image: postgres:16
    environment:
      POSTGRES_DB: smarthome
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${TASK2_DB_PASSWORD}
    volumes:
      - task2_pgdata:/var/lib/postgresql/data
      - ./db_coursework_555/task2_sql_vs_baas/sql:/sql
    restart: unless-stopped

  task2_web:
    build: ./db_coursework_555/task2_sql_vs_baas/web_app
    environment:
      DATABASE_URL: postgresql://postgres:${TASK2_DB_PASSWORD}@task2_db:5432/smarthome
      PARSE_SERVER_URL: ${PARSE_SERVER_URL}
      PARSE_APP_ID: ${PARSE_APP_ID}
      PARSE_REST_KEY: ${PARSE_REST_KEY}
      PARSE_USERNAME: ${PARSE_USERNAME}
      PARSE_PASSWORD: ${PARSE_PASSWORD}
      PARSE_HOME_ID: ${PARSE_HOME_ID}
    ports:
      - "8001:8001"
    depends_on:
      - task2_db
    volumes:
      - ./db_coursework_555/task2_sql_vs_baas/web_app:/code
      - ./db_coursework_555/task2_sql_vs_baas/console_app/adapters:/code/adapters
    restart: unless-stopped

volumes:
  task1_pgdata:
  task2_pgdata:
```

Запуск:
```bash
docker compose -f docker-compose.production.yml up -d --build
```

---

## Настройка Nginx (опционально)

Если хотите использовать доменные имена:

```nginx
server {
    listen 80;
    server_name task1.yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

server {
    listen 80;
    server_name task2.yourdomain.com;

    location / {
        proxy_pass http://localhost:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## GitHub Actions для автоматического деплоя (опционально)

Создайте `.github/workflows/deploy.yml`:

```yaml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to server
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.HOST }}
          username: ${{ secrets.USERNAME }}
          key: ${{ secrets.SSH_KEY }}
          script: |
            cd /path/to/project
            git pull
            docker compose -f docker-compose.production.yml up -d --build
```
