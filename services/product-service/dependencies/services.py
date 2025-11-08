"""Зависимости для сервисов"""
from fastapi import Depends
from sqlalchemy.orm import Session
from dependencies.database import get_db
from services.product_service import ProductService


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    """Dependency для получения ProductService"""
    return ProductService(db)

