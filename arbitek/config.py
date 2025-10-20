"""Configuration management for Arbitek Bot"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_workers: int = Field(default=4, alias="API_WORKERS")
    debug: bool = Field(default=False, alias="DEBUG")
    
    # Novita AI API
    novita_api_key: str = Field(alias="NOVITA_API_KEY")
    novita_api_url: str = Field(
        default="https://api.novita.ai/openai",
        alias="NOVITA_API_URL"
    )
    
    # Supabase
    supabase_url: str = Field(alias="SUPABASE_URL")
    supabase_key: str = Field(alias="SUPABASE_KEY")
    supabase_service_key: Optional[str] = Field(default=None, alias="SUPABASE_SERVICE_KEY")
    
    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    redis_ttl: int = Field(default=3600, alias="REDIS_TTL")
    
    # Security
    jwt_secret_key: str = Field(alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expiration_minutes: int = Field(default=60, alias="JWT_EXPIRATION_MINUTES")
    admin_username: str = Field(default="admin", alias="ADMIN_USERNAME")
    admin_password: str = Field(default="password", alias="ADMIN_PASSWORD")
    
    # Monitoring
    prometheus_port: int = Field(default=9090, alias="PROMETHEUS_PORT")
    grafana_port: int = Field(default=3000, alias="GRAFANA_PORT")
    enable_metrics: bool = Field(default=True, alias="ENABLE_METRICS")
    
    # LangGraph Configuration
    langgraph_state_ttl: int = Field(default=86400, alias="LANGGRAPH_STATE_TTL")
    langgraph_max_retries: int = Field(default=3, alias="LANGGRAPH_MAX_RETRIES")
    langgraph_retry_delay: int = Field(default=2, alias="LANGGRAPH_RETRY_DELAY")
    
    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_format: str = Field(default="json", alias="LOG_FORMAT")
    
    # Vector Store
    vector_store_type: str = Field(default="chromadb", alias="VECTOR_STORE_TYPE")
    chroma_persist_dir: str = Field(default="./data/chroma", alias="CHROMA_PERSIST_DIR")
    
    # Alerts
    slack_webhook_url: Optional[str] = Field(default=None, alias="SLACK_WEBHOOK_URL")
    alert_email: Optional[str] = Field(default=None, alias="ALERT_EMAIL")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
