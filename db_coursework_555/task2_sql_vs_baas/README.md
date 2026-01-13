# Курсовой проект 2: Сравнительный анализ SQL vs BaaS (Back4app)

Проект содержит:
- предметную область (сложная, с правами и бизнес‑логикой)
- реализацию в классическом SQL (PostgreSQL)
- реализацию в Back4app (Parse Server) — схема классов + Cloud Code + клиент через REST API
- консольное приложение (Python), выполняющее одинаковые операции для обеих БД
- **веб‑интерфейс (FastAPI)** для демонстрации работы обеих систем
- заполненную таблицу сравнительного анализа + выводы

## Предметная область
**Система управления умным домом**

Сущности:
- Пользователь (User)
- Дом (Home)
- Комната (Room)
- Устройство (Device) с типом (лампа/датчик/розетка)
- Роль пользователя в доме (owner/resident/guest)
- Сценарий автоматизации (AutomationRule) + триггер (событие) + действие
- Журнал событий (EventLog)

Бизнес‑логика (пример):
- гость может только читать состояние устройств, но не менять
- резидент может менять устройства, но не управлять правами
- владелец может всё

---

## Быстрый запуск (Docker, рекомендовано)

1) Запустите все сервисы (БД + веб‑интерфейс):
```bash
docker compose up -d --build
```

2) Инициализируйте БД:
```bash
docker compose exec db psql -U postgres -d smarthome -f /sql/schema.sql
docker compose exec db psql -U postgres -d smarthome -f /sql/seed.sql
```

3) Откройте веб‑интерфейс:
- http://localhost:8001

Остановка:
```bash
docker compose down
```

---

## Веб‑интерфейс

Веб‑приложение доступно по адресу http://localhost:8001 и позволяет:
- запускать демо для SQL (PostgreSQL)
- запускать демо для Back4app (BaaS)

Для работы с Back4app необходимо настроить переменные окружения (см. раздел ниже).

---

## Консольное приложение
### SQL режим
```bash
cd console_app
python -m venv .venv
pip install -r requirements.txt

# пример:
python app.py sql --dsn "postgresql://postgres:postgres@localhost:5433/smarthome" demo
```

### Back4app режим
1) Создайте приложение в Back4app.
2) Включите REST API (Parse).
3) Создайте классы (см. `back4app/classes.md`).
4) Загрузите Cloud Code (см. `back4app/cloud_code/main.js`).
5) Заполните `.env` по примеру `console_app/config.example.env`:
   ```env
   PARSE_SERVER_URL=https://parseapi.back4app.com
   PARSE_APP_ID=your_app_id
   PARSE_REST_KEY=your_rest_key
   PARSE_USERNAME=your_username
   PARSE_PASSWORD=your_password
   PARSE_HOME_ID=your_home_id
   ```
6) Запуск:
```bash
python app.py back4app demo
```

**Для веб‑интерфейса:** создайте файл `.env` в корне `task2_sql_vs_baas/` с теми же переменными.



