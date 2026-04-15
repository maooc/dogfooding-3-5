from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "任务管理API"
    SQLALCHEMY_DATABASE_URL: str = "sqlite:///./task_management.db"

    class Config:
        case_sensitive = True


settings = Settings()
