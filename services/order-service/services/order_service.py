"""Сервис для работы с заказами"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.order import Order, OrderStatus
from schemas.order import OrderCreate
from services.product_cache_service import ProductCacheService
from events.rabbitmq_publisher import RabbitMQPublisher


class OrderService:
    """Сервис для управления заказами"""
    
    def __init__(self, db: Session):
        self.db = db
        self.product_cache_service = ProductCacheService()
        self.rabbitmq_publisher = RabbitMQPublisher()
    
    def create_order(self, order_data: OrderCreate, user_id: int) -> Order:
        """Создать заказ"""
        # Получение информации о продукте из локального кэша
        product = self.product_cache_service.get_product(order_data.product_id)
        
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Продукт не найден. Возможно, данные еще не синхронизированы."
            )
        
        # Проверка наличия товара
        if product["stock"] < order_data.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Недостаточно товара на складе"
            )
        
        # Расчет общей стоимости
        total_price = product["price"] * order_data.quantity
        
        # Создание заказа со статусом PENDING
        new_order = Order(
            user_id=user_id,
            product_id=order_data.product_id,
            quantity=order_data.quantity,
            total_price=total_price,
            status=OrderStatus.PENDING
        )
        self.db.add(new_order)
        self.db.commit()
        self.db.refresh(new_order)
        
        # Публикация события резервирования продукта
        try:
            self.rabbitmq_publisher.publish_reserve_product_event(
                product_id=order_data.product_id,
                quantity=order_data.quantity,
                order_id=new_order.id
            )
            # После успешной публикации обновляем статус
            new_order.status = OrderStatus.CONFIRMED
            self.db.commit()
            self.db.refresh(new_order)
        except Exception as e:
            # Если не удалось опубликовать событие, оставляем статус PENDING
            pass
        
        return new_order
    
    def get_user_orders(self, user_id: int, skip: int = 0, limit: int = 100) -> list[Order]:
        """Получить заказы пользователя"""
        return self.db.query(Order).filter(
            Order.user_id == user_id
        ).offset(skip).limit(limit).all()
    
    def get_order_by_id(self, order_id: int, user_id: int) -> Order:
        """Получить заказ по ID"""
        order = self.db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()
        
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Заказ не найден"
            )
        
        return order
    
    def cancel_order(self, order_id: int, user_id: int) -> Order:
        """Отменить заказ"""
        order = self.get_order_by_id(order_id, user_id)
        
        if order.status == OrderStatus.CANCELLED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Заказ уже отменен"
            )
        
        if order.status == OrderStatus.COMPLETED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нельзя отменить выполненный заказ"
            )
        
        order.status = OrderStatus.CANCELLED
        self.db.commit()
        self.db.refresh(order)
        
        # Публикация события отмены заказа
        self.rabbitmq_publisher.publish_order_cancelled_event(order)
        
        return order

