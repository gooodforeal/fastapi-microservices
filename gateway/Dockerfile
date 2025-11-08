FROM python:3.11-slim

WORKDIR /app

# Копирование зависимостей и установка
COPY gateway/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода
COPY gateway /app

# Запуск приложения
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

