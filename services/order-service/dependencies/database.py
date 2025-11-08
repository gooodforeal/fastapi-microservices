"""Зависимости для работы с БД"""
from sqlalchemy.orm import Session
from config import settings
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../../'))
from shared.database import get_database_session


def get_db():
    """Dependency для получения сессии БД"""
    db = next(get_database_session(settings.database_url))
    try:
        yield db
    finally:
        db.close()

