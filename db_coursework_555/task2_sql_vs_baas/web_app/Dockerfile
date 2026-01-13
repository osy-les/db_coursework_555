FROM python:3.11-slim

WORKDIR /code

# Копируем requirements и устанавливаем зависимости
COPY web_app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем веб-приложение
COPY web_app/ .

# Копируем адаптеры из console_app
COPY console_app/adapters /code/adapters

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
