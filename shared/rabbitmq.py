"""
Общие утилиты для работы с RabbitMQ
"""
import json
import logging
from typing import Optional, Callable, Dict, Any
try:
    from pika import BlockingConnection, ConnectionParameters, PlainCredentials
    from pika.exceptions import AMQPConnectionError
except ImportError:
    # Для случаев, когда pika не установлена
    BlockingConnection = None
    ConnectionParameters = None
    PlainCredentials = None
    AMQPConnectionError = Exception
from contextlib import contextmanager
import threading

logger = logging.getLogger(__name__)


class RabbitMQClient:
    """Клиент для работы с RabbitMQ"""
    
    def __init__(self, rabbitmq_url: str):
        """
        Инициализация клиента RabbitMQ
        
        Args:
            rabbitmq_url: URL подключения к RabbitMQ (например: amqp://user:pass@host:port/)
        """
        self.rabbitmq_url = rabbitmq_url
        self.connection: Optional[BlockingConnection] = None
        self.channel = None
        self._parse_url()
    
    def _parse_url(self):
        """Парсинг URL для получения параметров подключения"""
        # Формат: amqp://user:password@host:port/vhost
        url = self.rabbitmq_url.replace("amqp://", "")
        if "@" in url:
            creds, rest = url.split("@", 1)
            if ":" in creds:
                self.username, self.password = creds.split(":", 1)
            else:
                self.username = creds
                self.password = ""
        else:
            self.username = "guest"
            self.password = "guest"
        
        if "/" in rest:
            parts = rest.split("/", 1)
            host_port = parts[0]
            self.vhost = parts[1] if parts[1] else "/"
            # URL-декодирование vhost (если нужно)
            if self.vhost != "/":
                self.vhost = self.vhost.replace("%2F", "/")
        else:
            host_port = rest
            self.vhost = "/"
        
        if ":" in host_port:
            self.host, port = host_port.split(":", 1)
            self.port = int(port)
        else:
            self.host = host_port
            self.port = 5672
    
    @contextmanager
    def get_connection(self):
        """Контекстный менеджер для получения соединения"""
        try:
            credentials = PlainCredentials(self.username, self.password)
            parameters = ConnectionParameters(
                host=self.host,
                port=self.port,
                virtual_host=self.vhost,
                credentials=credentials
            )
            connection = BlockingConnection(parameters)
            channel = connection.channel()
            yield channel
            channel.close()
            connection.close()
        except AMQPConnectionError as e:
            logger.error(f"Ошибка подключения к RabbitMQ: {e}")
            raise
    
    def publish_message(
        self,
        exchange: str,
        routing_key: str,
        message: Dict[Any, Any],
        exchange_type: str = "direct"
    ):
        """
        Публикация сообщения в очередь
        
        Args:
            exchange: Имя exchange
            routing_key: Ключ маршрутизации
            message: Сообщение для отправки (словарь)
            exchange_type: Тип exchange (direct, topic, fanout)
        """
        try:
            with self.get_connection() as channel:
                # Объявление exchange
                channel.exchange_declare(
                    exchange=exchange,
                    exchange_type=exchange_type,
                    durable=True
                )
                
                # Публикация сообщения
                channel.basic_publish(
                    exchange=exchange,
                    routing_key=routing_key,
                    body=json.dumps(message),
                    properties={
                        'delivery_mode': 2,  # Сообщение персистентное
                    }
                )
                logger.info(f"Сообщение отправлено в {exchange}/{routing_key}")
        except Exception as e:
            logger.error(f"Ошибка публикации сообщения: {e}")
            raise
    
    def declare_queue(self, queue_name: str, durable: bool = True):
        """
        Объявление очереди
        
        Args:
            queue_name: Имя очереди
            durable: Сохранять очередь после перезапуска RabbitMQ
        """
        with self.get_connection() as channel:
            channel.queue_declare(queue=queue_name, durable=durable)
    
    def bind_queue(
        self,
        queue_name: str,
        exchange: str,
        routing_key: str,
        exchange_type: str = "direct"
    ):
        """
        Привязка очереди к exchange
        
        Args:
            queue_name: Имя очереди
            exchange: Имя exchange
            routing_key: Ключ маршрутизации
            exchange_type: Тип exchange
        """
        with self.get_connection() as channel:
            channel.exchange_declare(
                exchange=exchange,
                exchange_type=exchange_type,
                durable=True
            )
            channel.queue_declare(queue=queue_name, durable=True)
            channel.queue_bind(
                exchange=exchange,
                queue=queue_name,
                routing_key=routing_key
            )
    
    def consume_messages(
        self,
        queue_name: str,
        callback: Callable,
        auto_ack: bool = False
    ):
        """
        Потребление сообщений из очереди
        
        Args:
            queue_name: Имя очереди
            callback: Функция обработки сообщения (принимает ch, method, properties, body)
            auto_ack: Автоматическое подтверждение получения сообщения
        """
        def on_message(ch, method, properties, body):
            try:
                message = json.loads(body)
                callback(message)
                if not auto_ack:
                    ch.basic_ack(delivery_tag=method.delivery_tag)
            except Exception as e:
                logger.error(f"Ошибка обработки сообщения: {e}")
                if not auto_ack:
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
        
        connection = None
        channel = None
        
        try:
            credentials = PlainCredentials(self.username, self.password)
            parameters = ConnectionParameters(
                host=self.host,
                port=self.port,
                virtual_host=self.vhost,
                credentials=credentials,
                heartbeat=600,
                blocked_connection_timeout=300
            )
            connection = BlockingConnection(parameters)
            channel = connection.channel()
            
            channel.queue_declare(queue=queue_name, durable=True)
            channel.basic_qos(prefetch_count=1)  # Обработка по одному сообщению
            channel.basic_consume(
                queue=queue_name,
                on_message_callback=on_message,
                auto_ack=auto_ack
            )
            
            logger.info(f"Ожидание сообщений в очереди {queue_name}...")
            channel.start_consuming()
        except KeyboardInterrupt:
            logger.info(f"Остановка потребления из очереди {queue_name}")
            if channel and channel.is_open:
                channel.stop_consuming()
        except Exception as e:
            logger.error(f"Ошибка при потреблении сообщений из {queue_name}: {e}")
        finally:
            if channel and channel.is_open:
                try:
                    channel.close()
                except Exception:
                    pass
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    pass
    
    def start_consumer_thread(
        self,
        queue_name: str,
        callback: Callable,
        auto_ack: bool = False
    ):
        """
        Запуск потребителя в отдельном потоке
        
        Args:
            queue_name: Имя очереди
            callback: Функция обработки сообщения
            auto_ack: Автоматическое подтверждение
        """
        thread = threading.Thread(
            target=self.consume_messages,
            args=(queue_name, callback, auto_ack),
            daemon=True
        )
        thread.start()
        return thread
    
    def rpc_call(
        self,
        exchange: str,
        routing_key: str,
        message: Dict[Any, Any],
        response_queue: str,
        timeout: int = 5
    ) -> Optional[Dict[Any, Any]]:
        """
        RPC вызов через RabbitMQ (Request-Reply паттерн)
        
        Args:
            exchange: Имя exchange
            routing_key: Ключ маршрутизации
            message: Сообщение запроса
            response_queue: Очередь для получения ответа
            timeout: Таймаут ожидания ответа в секундах
        
        Returns:
            Ответ от сервиса или None при таймауте
        """
        import uuid
        import time
        
        correlation_id = str(uuid.uuid4())
        message["correlation_id"] = correlation_id
        message["reply_to"] = response_queue
        
        response_received = {"data": None, "received": False}
        
        def on_response(ch, method, properties, body):
            if properties.correlation_id == correlation_id:
                response_received["data"] = json.loads(body)
                response_received["received"] = True
                ch.basic_ack(delivery_tag=method.delivery_tag)
                ch.stop_consuming()
        
        try:
            with self.get_connection() as channel:
                # Объявление временной очереди для ответа
                channel.queue_declare(queue=response_queue, exclusive=True, auto_delete=True)
                
                # Публикация запроса
                channel.exchange_declare(exchange=exchange, exchange_type="direct", durable=True)
                channel.basic_publish(
                    exchange=exchange,
                    routing_key=routing_key,
                    body=json.dumps(message),
                    properties={
                        'correlation_id': correlation_id,
                        'reply_to': response_queue,
                    }
                )
                
                # Ожидание ответа
                channel.basic_consume(
                    queue=response_queue,
                    on_message_callback=on_response,
                    auto_ack=False
                )
                
                # Таймаут ожидания
                start_time = time.time()
                while not response_received["received"]:
                    channel.connection.process_data_events(time_limit=0.1)
                    if time.time() - start_time > timeout:
                        return None
                
                return response_received["data"]
        except Exception as e:
            logger.error(f"Ошибка RPC вызова: {e}")
            return None

