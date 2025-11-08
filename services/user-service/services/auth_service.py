"""Сервис для аутентификации"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import timedelta
from models.user import User
from schemas.auth import LoginRequest, Token
from config import settings
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../../'))
from shared.auth import verify_password, create_access_token


class AuthService:
    """Сервис для аутентификации"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def login(self, login_data: LoginRequest) -> Token:
        """Вход пользователя"""
        user = self.db.query(User).filter(User.email == login_data.email).first()
        
        if not user or not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный email или пароль",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Пользователь неактивен"
            )
        
        # Создание токена
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email},
            secret_key=settings.secret_key,
            expires_delta=access_token_expires
        )
        
        return Token(access_token=access_token, token_type="bearer")

