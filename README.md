# FastAPI Микросервисы

Микросервисная архитектура на базе FastAPI с использованием event-driven подхода для асинхронной коммуникации между сервисами.

## 📋 Описание проекта

Проект представляет собой систему управления заказами (e-commerce платформу), построенную на принципах микросервисной архитектуры. Система состоит из нескольких независимых сервисов, каждый из которых отвечает за свою предметную область и взаимодействует с другими сервисами через API Gateway и асинхронные события.

## 🏗️ Архитектура

![Архитектура микросервисов](микросервисы.png)

### Компоненты системы

1. **API Gateway** (`gateway/`)
   - Единая точка входа для всех клиентских запросов
   - Маршрутизация запросов к соответствующим микросервисам
   - Централизованная аутентификация и авторизация
   - Порт: `8000`

2. **User Service** (`services/user-service/`)
   - Управление пользователями (регистрация, авторизация)
   - JWT токены для аутентификации
   - Собственная база данных PostgreSQL
   - Порт: `8001`

3. **Product Service** (`services/product-service/`)
   - Управление каталогом продуктов
   - Управление остатками товаров
   - Кэширование данных в Redis
   - Публикация событий о изменениях продуктов
   - Собственная база данных PostgreSQL
   - Порт: `8002`

4. **Order Service** (`services/order-service/`)
   - Управление заказами пользователей
   - Резервирование товаров через события
   - Кэширование информации о продуктах в Redis
   - Подписка на события от Product Service
   - Собственная база данных PostgreSQL
   - Порт: `8003`

### Инфраструктура

- **PostgreSQL** (3 экземпляра) - отдельная база данных для каждого сервиса
  - `user-db`: порт `5432`
  - `product-db`: порт `5433`
  - `order-db`: порт `5434`

- **Redis** - кэширование данных
  - Порт: `6379`
  - Используется для кэширования продуктов и оптимизации запросов

- **RabbitMQ** - брокер сообщений для асинхронной коммуникации
  - AMQP порт: `5672`
  - Management UI: `15672` (admin/admin_password)

## 🔄 Event-Driven Архитектура

Система использует асинхронную коммуникацию через RabbitMQ для слабой связанности сервисов:

### События Product Service:
- `product.created` - создание нового продукта
- `product.updated` - обновление продукта
- `product.deleted` - удаление продукта
- `product.stock.updated` - обновление остатков
- `product.reserve.response` - ответ на запрос резервирования

### События Order Service:
- `product.reserve` - запрос на резервирование товара

### Паттерны коммуникации:
- **Event-Driven** - сервисы подписываются на события других сервисов
- **Request-Reply (RPC)** - синхронные запросы через RabbitMQ для резервирования товаров

## 🛠️ Технологический стек

- **FastAPI** - веб-фреймворк для создания API
- **PostgreSQL** - реляционная база данных
- **Redis** - кэш и хранилище ключ-значение
- **RabbitMQ** - брокер сообщений
- **SQLAlchemy** - ORM для работы с базой данных
- **Pydantic** - валидация данных
- **JWT** - аутентификация
- **Docker & Docker Compose** - контейнеризация и оркестрация

## 🚀 Быстрый старт

### Требования

- Docker и Docker Compose
- Python 3.9+ (для локальной разработки)

### Запуск через Docker Compose

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd fastapi-microservices
```

2. Запустите все сервисы:
```bash
docker-compose up --build
```

3. Система будет доступна по адресам:
   - API Gateway: http://localhost:8000
   - User Service: http://localhost:8001
   - Product Service: http://localhost:8002
   - Order Service: http://localhost:8003
   - RabbitMQ Management: http://localhost:15672 (admin/admin_password)

### Локальная разработка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Настройте переменные окружения (создайте `.env` файлы в каждом сервисе)

3. Запустите инфраструктуру (БД, Redis, RabbitMQ):
```bash
docker-compose up -d user-db product-db order-db redis rabbitmq
```

4. Запустите сервисы:
```bash
# Terminal 1 - User Service
cd services/user-service
uvicorn main:app --reload --port 8001

# Terminal 2 - Product Service
cd services/product-service
uvicorn main:app --reload --port 8002

# Terminal 3 - Order Service
cd services/order-service
uvicorn main:app --reload --port 8003

# Terminal 4 - Gateway
cd gateway
uvicorn main:app --reload --port 8000
```

## 📚 API Endpoints

### Аутентификация (через Gateway)

- `POST /api/v1/auth/register` - регистрация нового пользователя
- `POST /api/v1/auth/login` - вход в систему
- `GET /api/v1/users/me` - получение информации о текущем пользователе (требует токен)

### Продукты (через Gateway)

- `GET /api/v1/products` - список продуктов (с пагинацией)
- `GET /api/v1/products/{product_id}` - информация о продукте
- `POST /api/v1/products` - создание продукта (требует токен)

### Заказы (через Gateway)

- `GET /api/v1/orders` - список заказов пользователя (требует токен)
- `POST /api/v1/orders` - создание заказа (требует токен)
- `GET /api/v1/orders/{order_id}` - информация о заказе (требует токен)

## 🔐 Аутентификация

Система использует JWT токены для аутентификации:

1. Пользователь регистрируется или входит через `/api/v1/auth/login`
2. Получает JWT токен в ответе
3. Использует токен в заголовке `Authorization: Bearer <token>` для защищенных endpoints

## 📁 Структура проекта

```
fastapi-microservices/
├── gateway/                 # API Gateway
│   ├── main.py             # Основной файл Gateway
│   └── requirements.txt
├── services/               # Микросервисы
│   ├── user-service/       # Сервис пользователей
│   ├── product-service/    # Сервис продуктов
│   └── order-service/      # Сервис заказов
│       ├── config.py       # Конфигурация
│       ├── main.py         # Точка входа
│       ├── models/         # SQLAlchemy модели
│       ├── schemas/        # Pydantic схемы
│       ├── routers/        # API роутеры
│       ├── services/       # Бизнес-логика
│       ├── events/         # RabbitMQ события
│       └── dependencies/   # Зависимости FastAPI
├── shared/                 # Общие модули
│   ├── auth.py            # Утилиты аутентификации
│   ├── database.py        # Настройка БД
│   └── rabbitmq.py        # Клиент RabbitMQ
├── docker-compose.yml      # Конфигурация Docker Compose
└── requirements.txt        # Общие зависимости
```

## 🎯 Принципы архитектуры

1. **Database per Service** - каждый сервис имеет свою базу данных
2. **API Gateway** - единая точка входа для клиентов
3. **Event-Driven** - асинхронная коммуникация через события
4. **Shared Libraries** - общие утилиты в модуле `shared/`
5. **Containerization** - все сервисы контейнеризированы
6. **Health Checks** - проверка здоровья сервисов и БД

## 🔍 Мониторинг

- **Health Checks**: каждый сервис имеет endpoint `/health`
- **RabbitMQ Management UI**: http://localhost:15672
- **Логи**: доступны через `docker-compose logs <service-name>`

## 🧪 Примеры использования

### Регистрация и создание заказа

```bash
# 1. Регистрация
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123", "full_name": "John Doe"}'

# 2. Вход
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'

# 3. Создание продукта (с токеном)
curl -X POST http://localhost:8000/api/v1/products \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"name": "Product 1", "price": 99.99, "stock": 10}'

# 4. Создание заказа (с токеном)
curl -X POST http://localhost:8000/api/v1/orders \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"product_id": 1, "quantity": 2}'
```

## 📝 Примечания

- В production окружении необходимо изменить секретные ключи в `docker-compose.yml`
- Для масштабирования можно запустить несколько экземпляров каждого сервиса
- Рекомендуется использовать переменные окружения для конфигурации

## 🤝 Разработка

Каждый сервис независим и может разрабатываться отдельно. Общие утилиты находятся в модуле `shared/`, который используется всеми сервисами.


