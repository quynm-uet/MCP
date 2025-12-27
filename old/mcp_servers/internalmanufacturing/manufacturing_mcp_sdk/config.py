"""Configuration for Manufacturing MCP SDK Server."""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application settings for MCP server."""
    
    # Server settings
    HOST: str = Field(default="0.0.0.0", env="MCP_HOST")
    PORT: int = Field(default=8002, env="MCP_PORT")
    
    # Database settings
    DATABASE_PATH: Path = Field(
        default=Path("./db_v2"), 
        env="DATABASE_PATH"
    )
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    
    # MCP specific settings
    MCP_TRANSPORT: str = Field(
        default="stdio",  # stdio, sse, or http
        env="MCP_TRANSPORT"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Create settings instance
settings = Settings()