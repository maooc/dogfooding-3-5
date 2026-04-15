"""
核心配置模块，管理应用配置和数据库引擎。
"""

from pydantic_settings import BaseSettings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


class Settings(BaseSettings):
    """应用配置类，管理所有环境变量和配置项。
    
    Attributes:
        DATABASE_URL: 数据库连接URL，默认使用SQLite本地文件。
        PROJECT_NAME: 项目名称，用于API文档标题。
        VERSION: API版本号。
    """
    DATABASE_URL: str = "sqlite:///./tasks.db"
    PROJECT_NAME: str = "Task Management API"
    VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"


settings = Settings()

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
