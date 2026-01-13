# Курсовые проекты по БД (2 задания)

В репозитории находятся две независимые работы:

1) `task1_integration_db/` — Интеграционная база данных на основе парсинга веб‑ресурсов  
   - категория: **ноутбуки**
   - 3 источника + дедупликация + веб‑интерфейс (FastAPI)
   - запуск через `docker-compose.yml` (см. README внутри папки)
   - **Веб-интерфейс:** http://localhost:8000

2) `task2_sql_vs_baas/` — Сравнительный анализ: классический SQL (PostgreSQL) vs BaaS (Back4app/Parse)  
   - предметная область: **умный дом с ролями**
   - SQL‑скрипты, схема Back4app, Cloud Code, консольное приложение, **веб‑интерфейс**, сравнительная таблица, выводы
   - инструкции по запуску — в README внутри папки
   - **Веб-интерфейс:** http://localhost:8001

---

## Быстрый старт

### Задание 1

```bash
cd task1_integration_db
docker compose up -d --build
docker compose exec app python -m pipeline.ingest --offline
```

Откройте http://localhost:8000

### Задание 2

```bash
cd task2_sql_vs_baas
docker compose up -d --build
docker compose exec db psql -U postgres -d smarthome -f /sql/schema.sql
docker compose exec db psql -U postgres -d smarthome -f /sql/seed.sql
```

Откройте http://localhost:8001

---

## Требования

- Docker Desktop (Windows/Mac) или Docker + Docker Compose (Linux)
- Python 3.11+ (для локального запуска без Docker)

---

## Публикация на хостинге

См. файл `DEPLOY.md` в корне репозитория для инструкций по деплою на различные платформы.

---

## Структура репозитория

```
db_coursework_555/
├── task1_integration_db/     # Задание 1: Интеграционная БД
│   ├── app/                  # FastAPI приложение
│   ├── pipeline/             # Загрузка и дедупликация данных
│   ├── scrapers/             # Парсеры источников
│   ├── data/                 # Оффлайн данные
│   └── sql/                  # Схема БД
│
└── task2_sql_vs_baas/        # Задание 2: SQL vs BaaS
    ├── web_app/              # Веб-интерфейс (FastAPI)
    ├── console_app/          # Консольное приложение
    ├── sql/                  # SQL скрипты и схема
    └── analysis/             # Сравнительный анализ
```
