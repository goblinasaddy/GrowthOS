import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "GrowthOS Backend"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Environment
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    SECRET_KEY: str = "growthos_master_secret_key_change_in_production"
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://growthos_user:growthos_password@localhost:5432/growthos"
    SQLITE_FALLBACK_URL: str = "sqlite+aiosqlite:///growthos.db"
    USE_SQLITE_FALLBACK: bool = True
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # LLM (Groq)
    GROQ_API_KEY: Optional[str] = None
    DEFAULT_LLM_MODEL: str = "openai/gpt-oss-120b"
    FALLBACK_LLM_MODEL: str = "qwen/qwen3.6-27b"
    
    # Razorpay (Test Mode)
    RAZORPAY_KEY_ID: str = "rzp_test_growthos_demo"
    RAZORPAY_KEY_SECRET: str = "growthos_test_secret"
    RAZORPAY_WEBHOOK_SECRET: str = "growthos_webhook_secret"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
