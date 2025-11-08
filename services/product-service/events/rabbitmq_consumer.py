"""Обработчики событий RabbitMQ"""
from config import settings
from services.product_service import ProductService
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../../'))
from shared.rabbitmq import RabbitMQClient
from shared.database import get_database_session


def handle_reserve_product_event(message: dict):
    """Обработчик события резервирования продукта"""
    try:
        order_id = message.get("order_id")
        product_id = message.get("product_id")
        quantity = message.get("quantity")
        
        # Получаем сессию БД
        db = next(get_database_session(settings.database_url))
        try:
            service = ProductService(db)
            product = service.reserve_product(product_id, quantity)
            
            # Публикация ответа об успешном резервировании
            service.rabbitmq_publisher.publish_reserve_response(
                order_id=order_id,
                product_id=product_id,
                quantity=quantity,
                status="reserved",
                remaining_stock=product.stock
            )
            
            print(f"Товар {product_id} зарезервирован. Остаток: {product.stock}")
        finally:
            db.close()
    except Exception as e:
        print(f"Ошибка обработки события резервирования: {e}")


def handle_order_cancelled_event(message: dict):
    """Обработчик события отмены заказа - возврат товара на склад"""
    try:
        product_id = message.get("product_id")
        quantity = message.get("quantity")
        
        db = next(get_database_session(settings.database_url))
        try:
            service = ProductService(db)
            product = service.return_product_stock(product_id, quantity)
            print(f"Товар {product_id} возвращен на склад. Количество: {quantity}, Остаток: {product.stock}")
        finally:
            db.close()
    except Exception as e:
        print(f"Ошибка обработки события отмены заказа: {e}")


def setup_rabbitmq_consumers(rabbitmq_client: RabbitMQClient):
    """Настройка потребителей RabbitMQ"""
    try:
        # Очереди для резервирования
        rabbitmq_client.declare_queue("product.reserve")
        rabbitmq_client.declare_queue("product.reserve.response")
        rabbitmq_client.bind_queue(
            "product.reserve",
            "order_exchange",
            "product.reserve",
            "direct"
        )
        rabbitmq_client.bind_queue(
            "product.reserve.response",
            "product_exchange",
            "product.reserve.response",
            "direct"
        )
        
        # Очередь для событий отмены заказов
        rabbitmq_client.declare_queue("order.cancelled")
        rabbitmq_client.bind_queue(
            "order.cancelled",
            "order_exchange",
            "order.cancelled",
            "direct"
        )
        
        # Запуск потребителя для резервирования
        rabbitmq_client.start_consumer_thread(
            queue_name="product.reserve",
            callback=handle_reserve_product_event,
            auto_ack=False
        )
        print("RabbitMQ consumer запущен для product.reserve")
        
        # Запуск потребителя для событий отмены заказов
        rabbitmq_client.start_consumer_thread(
            queue_name="order.cancelled",
            callback=handle_order_cancelled_event,
            auto_ack=False
        )
        print("RabbitMQ consumer запущен для order.cancelled")
        
    except Exception as e:
        print(f"Ошибка инициализации RabbitMQ: {e}")

