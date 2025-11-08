"""Зависимости"""
from .database import get_db
from .auth import verify_token
from .services import get_product_service

__all__ = ["get_db", "verify_token", "get_product_service"]

