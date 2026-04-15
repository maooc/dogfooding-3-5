from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """
    Application configuration settings.
    
    Attributes:
        app_name: Name of the application
        database_url: SQLite database connection URL
        debug: Debug mode flag
    """
    
    app_name: str = "Task Management API"
    database_url: str = "sqlite:///./tasks.db"
    debug: bool = True
    
    class Config:
        env_file = ".env"


settings = Settings()
