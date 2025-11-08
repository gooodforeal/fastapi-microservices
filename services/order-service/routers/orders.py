"""Роутеры для заказов"""
from fastapi import APIRouter, Depends, status
from typing import List

from schemas.order import OrderCreate, OrderResponse
from dependencies import verify_token, get_order_service
from services.order_service import OrderService

router = APIRouter(prefix="/api/v1/orders", tags=["orders"])


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    user: dict = Depends(verify_token),
    service: OrderService = Depends(get_order_service)
):
    """Создать заказ (требует аутентификации)"""
    return service.create_order(order_data, user["id"])


@router.get("", response_model=List[OrderResponse])
async def get_orders(
    skip: int = 0,
    limit: int = 100,
    user: dict = Depends(verify_token),
    service: OrderService = Depends(get_order_service)
):
    """Получить заказы пользователя (требует аутентификации)"""
    return service.get_user_orders(user["id"], skip, limit)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    user: dict = Depends(verify_token),
    service: OrderService = Depends(get_order_service)
):
    """Получить заказ по ID (требует аутентификации)"""
    return service.get_order_by_id(order_id, user["id"])


@router.put("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(
    order_id: int,
    user: dict = Depends(verify_token),
    service: OrderService = Depends(get_order_service)
):
    """Отменить заказ (требует аутентификации)"""
    return service.cancel_order(order_id, user["id"])

