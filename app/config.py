"""
Configurações da aplicação
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Configurações gerais da aplicação"""
    
    # API
    app_name: str = "Bot NFe Telegram"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # Telegram
    telegram_bot_token: str
    telegram_webhook_url: Optional[str] = None
    telegram_webhook_secret: Optional[str] = None  # Para validar requests
    use_webhook: bool = False  # False = polling, True = webhook
    
    # Database
    database_url: str = "postgresql+asyncpg://user:password@localhost/bot_nfe"
    
    # NFe
    nfe_api_url: Optional[str] = None
    nfe_api_key: Optional[str] = None
    
    # Security
    secret_key: str = "change-this-secret-key"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
