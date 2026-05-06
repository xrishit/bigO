from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "BigO Performance Analyzer"
    POSTGRES_URL: str = "postgresql://postgres:postgres@db:5432/bigo"
    REDIS_URL: str = "redis://redis:6379/0"
    CELERY_BROKER_URL: str = REDIS_URL
    CELERY_BACKEND_URL: str = REDIS_URL

    class Config:
        env_file = ".env"

settings = Settings()
