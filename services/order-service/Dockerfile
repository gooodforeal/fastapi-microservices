FROM python:3.11-slim

WORKDIR /app

# Копирование shared модулей
COPY shared /app/shared

# Копирование зависимостей и установка
COPY services/order-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода сервиса
COPY services/order-service /app

# Запуск приложения
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

