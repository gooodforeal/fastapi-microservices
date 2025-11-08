"""Роутеры для аутентификации"""
from fastapi import APIRouter, Depends, status

from schemas.user import UserCreate, UserResponse
from schemas.auth import LoginRequest, Token
from dependencies import get_user_service, get_auth_service
from services.user_service import UserService
from services.auth_service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    service: UserService = Depends(get_user_service)
):
    """Регистрация нового пользователя"""
    return service.create_user(user_data)


@router.post("/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    service: AuthService = Depends(get_auth_service)
):
    """Вход пользователя"""
    return service.login(login_data)

