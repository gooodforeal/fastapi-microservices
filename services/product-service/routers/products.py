"""Роутеры для продуктов"""
from fastapi import APIRouter, Depends, status
from typing import List

from schemas.product import ProductCreate, ProductUpdate, ProductResponse
from dependencies import verify_token, get_product_service
from services.product_service import ProductService

router = APIRouter(prefix="/api/v1/products", tags=["products"])


@router.get("", response_model=List[ProductResponse])
async def get_products(
    skip: int = 0,
    limit: int = 100,
    service: ProductService = Depends(get_product_service)
):
    """Получить список продуктов"""
    return service.get_products(skip, limit)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service)
):
    """Получить продукт по ID"""
    return service.get_product_by_id(product_id)


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    user: dict = Depends(verify_token),
    service: ProductService = Depends(get_product_service)
):
    """Создать продукт (требует аутентификации)"""
    return service.create_product(product_data)


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    user: dict = Depends(verify_token),
    service: ProductService = Depends(get_product_service)
):
    """Обновить продукт (требует аутентификации)"""
    return service.update_product(product_id, product_data)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    user: dict = Depends(verify_token),
    service: ProductService = Depends(get_product_service)
):
    """Удалить продукт (требует аутентификации)"""
    service.delete_product(product_id)
    return None


@router.post("/{product_id}/reserve")
async def reserve_product(
    product_id: int,
    quantity: int,
    service: ProductService = Depends(get_product_service)
):
    """Резервирование продукта (HTTP endpoint для обратной совместимости)"""
    product = service.reserve_product(product_id, quantity)
    return {"message": "Товар зарезервирован", "remaining_stock": product.stock}

