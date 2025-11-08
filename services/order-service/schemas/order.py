"""Схемы для заказов"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from models.order import OrderStatus


class OrderCreate(BaseModel):
    product_id: int
    quantity: int


class OrderResponse(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int
    total_price: float
    status: OrderStatus
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

