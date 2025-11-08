"""Зависимости"""
from .database import get_db
from .auth import get_current_user
from .services import get_user_service, get_auth_service

__all__ = ["get_db", "get_current_user", "get_user_service", "get_auth_service"]

