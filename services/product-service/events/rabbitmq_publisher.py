"""Публикация событий в RabbitMQ"""
from config import settings
from models.product import Product
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../../'))
from shared.rabbitmq import RabbitMQClient


class RabbitMQPublisher:
    """Класс для публикации событий в RabbitMQ"""
    
    def __init__(self):
        self._client = None
    
    @property
    def client(self) -> RabbitMQClient:
        """Получить клиент RabbitMQ (lazy initialization)"""
        if self._client is None:
            self._client = RabbitMQClient(settings.rabbitmq_url)
            self._setup_queues()
        return self._client
    
    def _setup_queues(self):
        """Настройка очередей для публикации"""
        try:
            # Очереди для резервирования
            self._client.declare_queue("product.reserve")
            self._client.declare_queue("product.reserve.response")
            self._client.bind_queue(
                "product.reserve",
                "order_exchange",
                "product.reserve",
                "direct"
            )
            self._client.bind_queue(
                "product.reserve.response",
                "product_exchange",
                "product.reserve.response",
                "direct"
            )
        except Exception as e:
            print(f"Ошибка настройки очередей RabbitMQ: {e}")
    
    def publish_product_event(self, event_type: str, product: Product):
        """Публикация события о продукте"""
        try:
            message = {
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": product.price,
                "stock": product.stock,
                "created_at": product.created_at.isoformat() if product.created_at else None,
                "updated_at": product.updated_at.isoformat() if product.updated_at else None,
                "event_type": event_type
            }
            
            self.client.publish_message(
                exchange="product_exchange",
                routing_key=event_type,
                message=message,
                exchange_type="direct"
            )
            print(f"Событие {event_type} опубликовано для продукта {product.id}")
        except Exception as e:
            print(f"Ошибка публикации события {event_type}: {e}")
    
    def publish_product_deleted_event(self, product_data: dict):
        """Публикация события удаления продукта"""
        if self._client is None:
            return
        
        try:
            message = {
                "id": product_data["id"],
                "event_type": "product.deleted"
            }
            self.client.publish_message(
                exchange="product_exchange",
                routing_key="product.deleted",
                message=message,
                exchange_type="direct"
            )
            print(f"Событие product.deleted опубликовано для продукта {product_data['id']}")
        except Exception as e:
            print(f"Ошибка публикации события удаления продукта: {e}")
    
    def publish_reserve_response(self, order_id: int, product_id: int, quantity: int, status: str, remaining_stock: int):
        """Публикация ответа об успешном резервировании"""
        if self._client is None:
            return
        
        try:
            response_message = {
                "order_id": order_id,
                "product_id": product_id,
                "quantity": quantity,
                "status": status,
                "remaining_stock": remaining_stock
            }
            self.client.publish_message(
                exchange="product_exchange",
                routing_key="product.reserve.response",
                message=response_message,
                exchange_type="direct"
            )
        except Exception as e:
            print(f"Ошибка публикации ответа о резервировании: {e}")

