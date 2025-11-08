"""Публикация событий в RabbitMQ"""
from fastapi import HTTPException, status
from config import settings
from models.order import Order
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
    
    def publish_reserve_product_event(self, product_id: int, quantity: int, order_id: int):
        """Публикация события резервирования продукта"""
        message = {
            "order_id": order_id,
            "product_id": product_id,
            "quantity": quantity,
            "event_type": "product.reserve"
        }
        
        try:
            self.client.publish_message(
                exchange="order_exchange",
                routing_key="product.reserve",
                message=message,
                exchange_type="direct"
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Ошибка публикации события: {str(e)}"
            )
    
    def publish_order_cancelled_event(self, order: Order):
        """Публикация события отмены заказа"""
        if self._client is None:
            return
        
        try:
            message = {
                "order_id": order.id,
                "product_id": order.product_id,
                "quantity": order.quantity,
                "event_type": "order.cancelled"
            }
            self.client.publish_message(
                exchange="order_exchange",
                routing_key="order.cancelled",
                message=message,
                exchange_type="direct"
            )
        except Exception as e:
            print(f"Ошибка публикации события отмены заказа: {e}")

