"""Обработчики событий RabbitMQ"""
from services.product_cache_service import ProductCacheService
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../../'))
from shared.rabbitmq import RabbitMQClient


def handle_product_created_event(message: dict):
    """Обработчик события создания продукта"""
    try:
        service = ProductCacheService()
        service.create_or_update_product(message)
        print(f"Продукт {message.get('id')} добавлен в Redis кэш")
    except Exception as e:
        print(f"Ошибка обработки события создания продукта: {e}")


def handle_product_updated_event(message: dict):
    """Обработчик события обновления продукта"""
    try:
        service = ProductCacheService()
        service.create_or_update_product(message)
        print(f"Продукт {message.get('id')} обновлен в Redis кэше")
    except Exception as e:
        print(f"Ошибка обработки события обновления продукта: {e}")


def handle_product_deleted_event(message: dict):
    """Обработчик события удаления продукта"""
    try:
        service = ProductCacheService()
        service.delete_product(message.get("id"))
        print(f"Продукт {message.get('id')} удален из Redis кэша")
    except Exception as e:
        print(f"Ошибка обработки события удаления продукта: {e}")


def handle_product_stock_updated_event(message: dict):
    """Обработчик события обновления остатка продукта"""
    try:
        service = ProductCacheService()
        service.update_stock(
            message.get("product_id"),
            message.get("stock", 0)
        )
        print(f"Остаток продукта {message.get('product_id')} обновлен в Redis")
    except Exception as e:
        print(f"Ошибка обработки события обновления остатка: {e}")


def setup_rabbitmq_consumers(rabbitmq_client: RabbitMQClient):
    """Настройка потребителей RabbitMQ"""
    try:
        # Очереди для событий продуктов
        rabbitmq_client.declare_queue("product.created")
        rabbitmq_client.declare_queue("product.updated")
        rabbitmq_client.declare_queue("product.deleted")
        rabbitmq_client.declare_queue("product.stock.updated")
        
        rabbitmq_client.bind_queue(
            "product.created",
            "product_exchange",
            "product.created",
            "direct"
        )
        rabbitmq_client.bind_queue(
            "product.updated",
            "product_exchange",
            "product.updated",
            "direct"
        )
        rabbitmq_client.bind_queue(
            "product.deleted",
            "product_exchange",
            "product.deleted",
            "direct"
        )
        rabbitmq_client.bind_queue(
            "product.stock.updated",
            "product_exchange",
            "product.stock.updated",
            "direct"
        )
        
        # Запуск потребителей событий продуктов
        rabbitmq_client.start_consumer_thread(
            queue_name="product.created",
            callback=handle_product_created_event,
            auto_ack=False
        )
        rabbitmq_client.start_consumer_thread(
            queue_name="product.updated",
            callback=handle_product_updated_event,
            auto_ack=False
        )
        rabbitmq_client.start_consumer_thread(
            queue_name="product.deleted",
            callback=handle_product_deleted_event,
            auto_ack=False
        )
        rabbitmq_client.start_consumer_thread(
            queue_name="product.stock.updated",
            callback=handle_product_stock_updated_event,
            auto_ack=False
        )
        
        print("Event-Driven consumers запущены для продуктов")
    except Exception as e:
        print(f"Ошибка инициализации RabbitMQ: {e}")

