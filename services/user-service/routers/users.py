"""Роутеры для пользователей"""
from fastapi import APIRouter, Depends

from schemas.user import UserResponse
from dependencies import get_current_user, get_user_service
from models.user import User
from services.user_service import UserService

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Получить информацию о текущем пользователе"""
    return current_user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service)
):
    """Получить пользователя по ID"""
    return service.get_user_by_id(user_id)

