"""
Общие настройки конфигурации
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Базовые настройки"""
    # Database
    database_url: str
    
    # Redis
    redis_url: Optional[str] = "redis://localhost:6379/0"
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Service URLs
    user_service_url: Optional[str] = None
    product_service_url: Optional[str] = None
    order_service_url: Optional[str] = None
    
    # CORS
    cors_origins: list = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False

