"""
Configuration Management
Loads configuration from environment variables and config files
"""

import os
from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings
from pydantic import Field

from .constants import DefaultConfig


class Settings(BaseSettings):
    """Application settings"""

    # Environment
    env: str = Field(default="development", alias="SPAMSMARTAI_ENV")

    # API
    api_version: str = "v1"
    api_title: str = "Thunderbird SpamSmartAI API"
    api_description: str = "Local AI-powered email management system"

    # Server
    host: str = Field(default=DefaultConfig.SERVER_HOST, alias="SPAMSMARTAI_HOST")
    port: int = Field(default=DefaultConfig.SERVER_PORT, alias="SPAMSMARTAI_PORT")

    # Database
    db_path: str = Field(default=DefaultConfig.DB_PATH, alias="SPAMSMARTAI_DB_PATH")

    # Ollama
    ollama_host: str = Field(
        default=DefaultConfig.OLLAMA_HOST, alias="SPAMSMARTAI_OLLAMA_HOST"
    )
    ollama_model: str = Field(
        default=DefaultConfig.OLLAMA_MODEL, alias="SPAMSMARTAI_OLLAMA_MODEL"
    )
    ollama_timeout: int = Field(
        default=DefaultConfig.OLLAMA_TIMEOUT, alias="SPAMSMARTAI_OLLAMA_TIMEOUT"
    )

    # Embedding
    embedding_model: str = Field(
        default=DefaultConfig.EMBEDDING_MODEL, alias="SPAMSMARTAI_EMBEDDING_MODEL"
    )
    embedding_dimension: int = DefaultConfig.EMBEDDING_DIMENSION

    # Logging
    log_level: str = Field(default=DefaultConfig.LOG_LEVEL, alias="SPAMSMARTAI_LOG_LEVEL")
    log_path: str = Field(default=DefaultConfig.LOG_PATH, alias="SPAMSMARTAI_LOG_PATH")

    # Config file path
    config_path: Optional[str] = Field(
        default="./config/backend.yaml", alias="SPAMSMARTAI_CONFIG_PATH"
    )

    # CORS (for extension)
    cors_origins: list[str] = Field(
        default_factory=lambda: ["moz-extension://*", "http://127.0.0.1:*"]
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @property
    def is_development(self) -> bool:
        """Check if running in development mode"""
        return self.env == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode"""
        return self.env == "production"

    @property
    def is_test(self) -> bool:
        """Check if running in test mode"""
        return self.env == "test"

    @property
    def database_url(self) -> str:
        """Get SQLAlchemy database URL"""
        db_path = Path(self.db_path).resolve()
        return f"sqlite:///{db_path}"

    def ensure_directories(self):
        """Ensure required directories exist"""
        # Database directory
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)

        # Log directory
        log_dir = Path(self.log_path)
        log_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()

# Ensure directories on import
settings.ensure_directories()
