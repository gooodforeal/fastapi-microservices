"""Зависимости для сервисов"""
from fastapi import Depends
from sqlalchemy.orm import Session
from dependencies.database import get_db
from services.user_service import UserService
from services.auth_service import AuthService


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Dependency для получения UserService"""
    return UserService(db)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """Dependency для получения AuthService"""
    return AuthService(db)

