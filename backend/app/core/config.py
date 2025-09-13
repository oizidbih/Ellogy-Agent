from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # App settings
    app_name: str = "DeepResearchAgent Web"
    debug: bool = False
    version: str = "1.0.0"
    
    # CORS settings
    backend_cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8080"]
    
    # DeepResearchAgent settings
    deepresearch_agent_path: str = "../DeepResearchAgent"
    default_model_id: str = "gpt-4.1"
    max_concurrent_sessions: int = 10
    session_timeout_seconds: int = 3600
    
    # Redis settings (for session management)
    redis_url: str = "redis://localhost:6379"
    
    # Security
    secret_key: str = "your-secret-key-change-this"
    access_token_expire_minutes: int = 60
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()