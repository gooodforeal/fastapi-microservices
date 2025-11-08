"""
Order Service - управление заказами
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# Добавляем путь к shared модулям
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from shared.database import init_db
from shared.rabbitmq import RabbitMQClient
from config import settings
from routers import orders_router
from events.rabbitmq_consumer import setup_rabbitmq_consumers
from services.redis_client import redis_client

app = FastAPI(
    title="Order Service",
    description="Сервис управления заказами",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(orders_router)


@app.get("/")
async def root():
    """Корневой endpoint"""
    return {"message": "Order Service", "version": "1.0.0"}


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy"}


@app.on_event("startup")
async def startup():
    """Инициализация базы данных, Redis и RabbitMQ при запуске"""
    init_db(settings.database_url)
    
    # Проверка подключения к Redis
    try:
        redis_client.client.ping()
        print("Подключение к Redis установлено")
    except Exception as e:
        print(f"Ошибка подключения к Redis: {e}")
    
    # Инициализация RabbitMQ и настройка потребителей
    rabbitmq_client = RabbitMQClient(settings.rabbitmq_url)
    setup_rabbitmq_consumers(rabbitmq_client)


@app.on_event("shutdown")
async def shutdown():
    """Закрытие соединений при завершении"""
    redis_client.close()
    print("Соединение с Redis закрыто")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
