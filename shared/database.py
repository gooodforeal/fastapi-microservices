"""
Общие утилиты для работы с базой данных
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from typing import Generator

Base = declarative_base()


def get_database_session(database_url: str) -> Generator:
    """Создание сессии базы данных"""
    engine = create_engine(database_url, pool_pre_ping=True)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()


def init_db(database_url: str):
    """Инициализация базы данных"""
    engine = create_engine(database_url)
    Base.metadata.create_all(bind=engine)

