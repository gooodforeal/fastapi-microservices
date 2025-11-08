"""
User Service - управление пользователями и аутентификация
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# Добавляем путь к shared модулям
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from shared.database import init_db
from config import settings
from routers import auth_router, users_router

app = FastAPI(
    title="User Service",
    description="Сервис управления пользователями и аутентификации",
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
app.include_router(auth_router)
app.include_router(users_router)


@app.get("/")
async def root():
    """Корневой endpoint"""
    return {"message": "User Service", "version": "1.0.0"}


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy"}


@app.on_event("startup")
async def startup():
    """Инициализация базы данных при запуске"""
    init_db(settings.database_url)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
