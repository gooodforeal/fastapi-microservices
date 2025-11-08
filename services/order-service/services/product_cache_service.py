"""Сервис для работы с кэшем продуктов в Redis"""
from typing import Optional
from services.redis_client import redis_client


class ProductCacheService:
    """Сервис для управления кэшем продуктов в Redis"""
    
    def __init__(self):
        self.redis = redis_client
        self.key_prefix = "product:"
    
    def _get_key(self, product_id: int) -> str:
        """Получить ключ Redis для продукта"""
        return f"{self.key_prefix}{product_id}"
    
    def get_product(self, product_id: int) -> Optional[dict]:
        """Получение информации о продукте из Redis кэша"""
        key = self._get_key(product_id)
        product_data = self.redis.get(key)
        
        if product_data:
            # Убеждаемся, что все поля имеют правильные типы
            return {
                "id": int(product_data.get("id", product_id)),
                "name": product_data.get("name", ""),
                "description": product_data.get("description"),
                "price": float(product_data.get("price", 0)),
                "stock": int(product_data.get("stock", 0))
            }
        return None
    
    def create_or_update_product(self, product_data: dict):
        """Создать или обновить продукт в Redis кэше"""
        product_id = product_data.get("id")
        if not product_id:
            raise ValueError("product_id обязателен")
        
        key = self._get_key(product_id)
        
        # Подготовка данных для сохранения
        cache_data = {
            "id": product_id,
            "name": product_data.get("name", ""),
            "description": product_data.get("description"),
            "price": float(product_data.get("price", 0)),
            "stock": int(product_data.get("stock", 0))
        }
        
        # Сохранение в Redis (без TTL - данные хранятся до явного удаления)
        self.redis.set(key, cache_data)
        return cache_data
    
    def delete_product(self, product_id: int):
        """Удалить продукт из Redis кэша"""
        key = self._get_key(product_id)
        self.redis.delete(key)
    
    def update_stock(self, product_id: int, stock: int):
        """Обновить остаток продукта в Redis"""
        key = self._get_key(product_id)
        product_data = self.redis.get(key)
        
        if product_data:
            product_data["stock"] = stock
            self.redis.set(key, product_data)
        else:
            # Если продукта нет, создаем минимальную запись
            self.redis.set(key, {
                "id": product_id,
                "name": "",
                "description": None,
                "price": 0.0,
                "stock": stock
            })

