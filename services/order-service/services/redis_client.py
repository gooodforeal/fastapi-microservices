"""Redis клиент для кэширования"""
import redis
import json
from typing import Optional
from config import settings


class RedisClient:
    """Клиент для работы с Redis"""
    
    def __init__(self):
        self._client = None
    
    @property
    def client(self) -> redis.Redis:
        """Получить клиент Redis (lazy initialization)"""
        if self._client is None:
            self._client = redis.from_url(
                settings.redis_url,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )
        return self._client
    
    def get(self, key: str) -> Optional[dict]:
        """Получить значение по ключу"""
        try:
            value = self.client.get(key)
            if value:
                return json.loads(value)
            return None
        except (redis.RedisError, json.JSONDecodeError) as e:
            print(f"Ошибка получения из Redis: {e}")
            return None
    
    def set(self, key: str, value: dict, ex: Optional[int] = None):
        """Установить значение по ключу"""
        try:
            self.client.set(
                key,
                json.dumps(value),
                ex=ex  # TTL в секундах (None = без истечения)
            )
        except (redis.RedisError, TypeError) as e:
            print(f"Ошибка записи в Redis: {e}")
            raise
    
    def delete(self, key: str):
        """Удалить ключ"""
        try:
            self.client.delete(key)
        except redis.RedisError as e:
            print(f"Ошибка удаления из Redis: {e}")
    
    def exists(self, key: str) -> bool:
        """Проверить существование ключа"""
        try:
            return self.client.exists(key) > 0
        except redis.RedisError as e:
            print(f"Ошибка проверки существования ключа: {e}")
            return False
    
    def close(self):
        """Закрыть соединение"""
        if self._client:
            self._client.close()
            self._client = None


# Глобальный экземпляр Redis клиента
redis_client = RedisClient()

