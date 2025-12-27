"""Configuration management for CLI MCP Client."""

from typing import Optional

from pydantic import BaseModel, Field


class Config(BaseModel):
    """Configuration for CLI MCP Client."""
    
    # Model configuration
    model: str = Field(..., description="LLM model to use (anthropic or openai)")
    
    # Server configuration
    server_url: str = Field(..., description="MCP server endpoint URL")
    
    # API keys
    anthropic_api_key: Optional[str] = Field(None, description="Anthropic API key")
    openai_api_key: Optional[str] = Field(None, description="OpenAI API key")
    jwt_token: str = Field(..., description="JWT token for MCP server authentication")
    
    # Runtime configuration
    verbose: bool = Field(False, description="Enable verbose output")
    interactive: bool = Field(False, description="Enable interactive mode")
    
    # Model settings
    max_tokens: int = Field(4000, description="Maximum tokens for LLM response")
    temperature: float = Field(0.1, description="Temperature for LLM sampling")
    
    # Timeout settings
    mcp_timeout: int = Field(30, description="MCP connection timeout in seconds")
    llm_timeout: int = Field(60, description="LLM API timeout in seconds")
    
    class Config:
        """Pydantic config."""
        extra = "forbid"
        validate_assignment = True 