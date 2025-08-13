from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    # Database
    database_url: str
    
    # Security
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    
    # PostgreSQL for docker-compose
    postgres_db: str
    postgres_user: str
    postgres_password: str
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()