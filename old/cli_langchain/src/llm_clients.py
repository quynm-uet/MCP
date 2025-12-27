"""LangChain-based LLM client factory for multiple providers."""

from typing import Any, Dict, List, Optional

from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage, AIMessage, ToolMessage

from .config import Config


class LangChainLLMFactory:
    """Factory for creating LangChain LLM instances."""
    
    @staticmethod
    def create_llm(config: Config) -> BaseChatModel:
        """Create a LangChain LLM instance based on the configuration."""
        if config.model == "anthropic":
            if not config.anthropic_api_key:
                raise ValueError("Anthropic API key is required")
            
            return ChatAnthropic(
                model=config.model_name or "claude-3-5-sonnet-20241022",
                api_key=config.anthropic_api_key,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                timeout=config.llm_timeout
            )
        
        elif config.model == "openai":
            if not config.openai_api_key:
                raise ValueError("OpenAI API key is required")
            
            return ChatOpenAI(
                model=config.model_name or "gpt-4o",
                api_key=config.openai_api_key,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                timeout=config.llm_timeout,
                base_url=config.base_url
            )
        
        elif config.model == "gemini":
            if not config.google_api_key:
                raise ValueError("Google API key is required")
            
            return ChatGoogleGenerativeAI(
                model=config.model_name or "gemini-pro",
                google_api_key=config.google_api_key,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                timeout=config.llm_timeout
            )
        
        else:
            raise ValueError(f"Unsupported model provider: {config.model}")


def create_llm_client(config: Config) -> BaseChatModel:
    """Factory function to create the appropriate LLM client."""
    return LangChainLLMFactory.create_llm(config) 