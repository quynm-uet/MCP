"""LLM client implementations for Anthropic and OpenAI."""

import json
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

import anthropic
import openai
from anthropic.types import Message
from openai.types.chat import ChatCompletion

from .config import Config


class LLMClient(ABC):
    """Abstract base class for LLM clients."""
    
    def __init__(self, config: Config):
        self.config = config
    
    @abstractmethod
    async def send_message(
        self, 
        messages: List[Dict[str, Any]], 
        tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send a message to the LLM and return the response."""
        pass


class AnthropicClient(LLMClient):
    """Anthropic Claude client."""
    
    def __init__(self, config: Config):
        super().__init__(config)
        if not config.anthropic_api_key:
            raise ValueError("Anthropic API key is required")
        
        self.client = anthropic.AsyncAnthropic(
            api_key=config.anthropic_api_key,
            timeout=config.llm_timeout
        )
    
    async def send_message(
        self, 
        messages: List[Dict[str, Any]], 
        tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send a message to Claude and return the response."""
        try:
            # Convert messages to Anthropic format
            anthropic_messages = []
            system_message = ""
            
            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    anthropic_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            # Convert tools to Anthropic format if provided
            anthropic_tools = None
            if tools:
                anthropic_tools = []
                for tool in tools:
                    anthropic_tools.append({
                        "name": tool["name"],
                        "description": tool["description"],
                        "input_schema": tool["inputSchema"]
                    })
            
            # Make the API call
            response = await self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                system=system_message if system_message else None,
                messages=anthropic_messages,
                tools=anthropic_tools if anthropic_tools else None
            )
            
            # Convert response to standard format
            return self._format_anthropic_response(response)
        
        except Exception as e:
            raise Exception(f"Anthropic API error: {e}")
    
    def _format_anthropic_response(self, response: Message) -> Dict[str, Any]:
        """Format Anthropic response to standard format."""
        result = {
            "role": "assistant",
            "content": "",
            "tool_calls": []
        }
        
        for content_block in response.content:
            if content_block.type == "text":
                result["content"] += content_block.text
            elif content_block.type == "tool_use":
                result["tool_calls"].append({
                    "id": content_block.id,
                    "name": content_block.name,
                    "arguments": content_block.input
                })
        
        return result


class OpenAIClient(LLMClient):
    """OpenAI GPT client."""
    
    def __init__(self, config: Config):
        super().__init__(config)
        if not config.openai_api_key:
            raise ValueError("OpenAI API key is required")
        
        self.client = openai.AsyncOpenAI(
            api_key=config.openai_api_key,
            timeout=config.llm_timeout
        )
    
    async def send_message(
        self, 
        messages: List[Dict[str, Any]], 
        tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send a message to GPT and return the response."""
        try:
            # Convert tools to OpenAI format if provided
            openai_tools = None
            if tools:
                openai_tools = []
                for tool in tools:
                    openai_tools.append({
                        "type": "function",
                        "function": {
                            "name": tool["name"],
                            "description": tool["description"],
                            "parameters": tool["inputSchema"]
                        }
                    })
            
            # Make the API call
            response = await self.client.chat.completions.create(
                model="gpt-4o",
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                messages=messages,
                tools=openai_tools if openai_tools else None,
                tool_choice="auto" if openai_tools else None
            )
            
            # Convert response to standard format
            return self._format_openai_response(response)
        
        except Exception as e:
            raise Exception(f"OpenAI API error: {e}")
    
    def _format_openai_response(self, response: ChatCompletion) -> Dict[str, Any]:
        """Format OpenAI response to standard format."""
        message = response.choices[0].message
        
        result = {
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": []
        }
        
        if message.tool_calls:
            for tool_call in message.tool_calls:
                result["tool_calls"].append({
                    "id": tool_call.id,
                    "name": tool_call.function.name,
                    "arguments": json.loads(tool_call.function.arguments)
                })
        
        return result


def create_llm_client(config: Config) -> LLMClient:
    """Factory function to create the appropriate LLM client."""
    if config.model == "anthropic":
        return AnthropicClient(config)
    elif config.model == "openai":
        return OpenAIClient(config)
    else:
        raise ValueError(f"Unsupported model: {config.model}") 