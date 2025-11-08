"""
API Gateway - единая точка входа для всех микросервисов
"""
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic_settings import BaseSettings
import httpx
from typing import Optional
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Настройки Gateway"""
    user_service_url: str = "http://user-service:8000"
    product_service_url: str = "http://product-service:8000"
    order_service_url: str = "http://order-service:8000"
    secret_key: str = "your-secret-key-change-in-production"
    
    class Config:
        env_file = ".env"


settings = Settings()
app = FastAPI(
    title="API Gateway",
    description="Единая точка входа для микросервисов",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def get_current_user(request: Request) -> Optional[dict]:
    """Получение текущего пользователя из токена"""
    authorization = request.headers.get("Authorization")
    if not authorization:
        return None
    
    try:
        token = authorization.split(" ")[1]
        # Проверка токена через User Service
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.user_service_url}/api/v1/users/me",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5.0
            )
            if response.status_code == 200:
                return response.json()
    except Exception as e:
        logger.error(f"Ошибка проверки токена: {e}")
    return None


@app.get("/")
async def root():
    """Корневой endpoint"""
    return {
        "message": "API Gateway",
        "version": "1.0.0",
        "services": {
            "user": settings.user_service_url,
            "product": settings.product_service_url,
            "order": settings.order_service_url
        }
    }


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy"}


# ========== Auth Routes ==========
@app.post("/api/v1/auth/register")
async def register(request: Request):
    """Регистрация пользователя"""
    try:
        body = await request.json()
    except Exception:
        body = {}
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{settings.user_service_url}/api/v1/auth/register",
            json=body,
            timeout=10.0
        )
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )


@app.post("/api/v1/auth/login")
async def login(request: Request):
    """Вход пользователя"""
    try:
        body = await request.json()
    except Exception:
        body = {}
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{settings.user_service_url}/api/v1/auth/login",
            json=body,
            timeout=10.0
        )
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )


# ========== User Routes ==========
@app.get("/api/v1/users/me")
async def get_current_user_info(user: dict = Depends(get_current_user)):
    """Получить информацию о текущем пользователе"""
    if not user:
        raise HTTPException(status_code=401, detail="Не авторизован")
    return user


# ========== Product Routes ==========
@app.get("/api/v1/products")
async def get_products(request: Request, skip: int = 0, limit: int = 100):
    """Получить список продуктов"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{settings.product_service_url}/api/v1/products",
            params={"skip": skip, "limit": limit},
            timeout=10.0
        )
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )


@app.get("/api/v1/products/{product_id}")
async def get_product(product_id: int):
    """Получить продукт по ID"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{settings.product_service_url}/api/v1/products/{product_id}",
            timeout=10.0
        )
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )


@app.post("/api/v1/products")
async def create_product(request: Request, user: dict = Depends(get_current_user)):
    """Создать продукт (требует аутентификации)"""
    if not user:
        raise HTTPException(status_code=401, detail="Не авторизован")
    
    try:
        body = await request.json()
    except Exception:
        body = {}
    
    token = request.headers.get("Authorization", "").split(" ")[1] if "Authorization" in request.headers else ""
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{settings.product_service_url}/api/v1/products",
            json=body,
            headers={"Authorization": f"Bearer {token}"},
            timeout=10.0
        )
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )


# ========== Order Routes ==========
@app.get("/api/v1/orders")
async def get_orders(request: Request, user: dict = Depends(get_current_user)):
    """Получить заказы пользователя (требует аутентификации)"""
    if not user:
        raise HTTPException(status_code=401, detail="Не авторизован")
    
    token = request.headers.get("Authorization", "").split(" ")[1] if "Authorization" in request.headers else ""
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{settings.order_service_url}/api/v1/orders",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10.0
        )
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )


@app.post("/api/v1/orders")
async def create_order(request: Request, user: dict = Depends(get_current_user)):
    """Создать заказ (требует аутентификации)"""
    if not user:
        raise HTTPException(status_code=401, detail="Не авторизован")
    
    try:
        body = await request.json()
    except Exception:
        body = {}
    
    token = request.headers.get("Authorization", "").split(" ")[1] if "Authorization" in request.headers else ""
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{settings.order_service_url}/api/v1/orders",
            json=body,
            headers={"Authorization": f"Bearer {token}"},
            timeout=10.0
        )
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )


@app.get("/api/v1/orders/{order_id}")
async def get_order(order_id: int, request: Request, user: dict = Depends(get_current_user)):
    """Получить заказ по ID (требует аутентификации)"""
    if not user:
        raise HTTPException(status_code=401, detail="Не авторизован")
    
    token = request.headers.get("Authorization", "").split(" ")[1] if "Authorization" in request.headers else ""
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{settings.order_service_url}/api/v1/orders/{order_id}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10.0
        )
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

