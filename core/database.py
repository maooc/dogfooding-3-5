"""
数据库会话管理模块，提供依赖注入功能。
"""

from typing import Generator
from sqlalchemy.orm import Session
from core.config import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """获取数据库会话的依赖函数，用于FastAPI依赖注入。
    
    Yields:
        Session: SQLAlchemy数据库会话对象。
        
    Note:
        使用yield确保会话在使用后正确关闭，避免资源泄漏。
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
