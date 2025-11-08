"""Сервис для работы с продуктами"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from models.product import Product
from schemas.product import ProductCreate, ProductUpdate
from events.rabbitmq_publisher import RabbitMQPublisher


class ProductService:
    """Сервис для управления продуктами"""
    
    def __init__(self, db: Session):
        self.db = db
        self.rabbitmq_publisher = RabbitMQPublisher()
    
    def get_products(self, skip: int = 0, limit: int = 100) -> List[Product]:
        """Получить список продуктов"""
        return self.db.query(Product).offset(skip).limit(limit).all()
    
    def get_product_by_id(self, product_id: int) -> Product:
        """Получить продукт по ID"""
        product = self.db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Продукт не найден"
            )
        return product
    
    def create_product(self, product_data: ProductCreate) -> Product:
        """Создать продукт"""
        new_product = Product(**product_data.dict())
        self.db.add(new_product)
        self.db.commit()
        self.db.refresh(new_product)
        
        # Публикация события создания продукта
        self.rabbitmq_publisher.publish_product_event("product.created", new_product)
        
        return new_product
    
    def update_product(self, product_id: int, product_data: ProductUpdate) -> Product:
        """Обновить продукт"""
        product = self.get_product_by_id(product_id)
        
        update_data = product_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)
        
        self.db.commit()
        self.db.refresh(product)
        
        # Публикация события обновления продукта
        self.rabbitmq_publisher.publish_product_event("product.updated", product)
        
        return product
    
    def delete_product(self, product_id: int):
        """Удалить продукт"""
        product = self.get_product_by_id(product_id)
        
        # Сохраняем данные перед удалением для события
        product_data = {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "stock": product.stock
        }
        
        self.db.delete(product)
        self.db.commit()
        
        # Публикация события удаления продукта
        self.rabbitmq_publisher.publish_product_deleted_event(product_data)
    
    def reserve_product(self, product_id: int, quantity: int) -> Product:
        """Резервирование продукта"""
        product = self.get_product_by_id(product_id)
        
        if product.stock < quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Недостаточно товара на складе"
            )
        
        product.stock -= quantity
        self.db.commit()
        self.db.refresh(product)
        
        # Публикация события обновления остатка
        self.rabbitmq_publisher.publish_product_event("product.stock.updated", product)
        
        return product
    
    def return_product_stock(self, product_id: int, quantity: int) -> Product:
        """Возврат товара на склад"""
        product = self.get_product_by_id(product_id)
        
        product.stock += quantity
        self.db.commit()
        self.db.refresh(product)
        
        # Публикация события обновления остатка
        self.rabbitmq_publisher.publish_product_event("product.stock.updated", product)
        
        return product

