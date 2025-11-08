"""Зависимости для сервисов"""
from fastapi import Depends
from sqlalchemy.orm import Session
from dependencies.database import get_db
from services.order_service import OrderService


def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    """Dependency для получения OrderService"""
    return OrderService(db)

