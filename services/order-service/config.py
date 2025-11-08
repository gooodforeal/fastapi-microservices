"""Конфигурация Order Service"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    secret_key: str
    user_service_url: str = "http://user-service:8000"
    rabbitmq_url: str = "amqp://admin:admin_password@rabbitmq:5672/%2F"
    redis_url: str = "redis://redis:6379/2"
    
    class Config:
        env_file = ".env"


settings = Settings()

