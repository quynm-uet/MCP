"""LangChain MCP client wrapper for connecting to mock servers."""

import json
from typing import Any, Dict, List, Optional

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_core.tools import BaseTool

from .config import Config


class LangChainMCPClient:
    """LangChain MCP client for connecting to mock servers."""
    
    def __init__(self, config: Config):
        self.config = config
        self.session: Optional[ClientSession] = None
        self.tools: List[BaseTool] = []
        self._connection = None
        self._streams = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.disconnect()
    
    async def connect(self) -> None:
        """Connect to the MCP server and initialize the session."""
        headers = {
            "Authorization": f"Bearer {self.config.jwt_token}",
            "Content-Type": "application/json",
            "x-ms-client-session-id": "cli-mcp-client-session",
        }
        
        try:
            # Create the streamable HTTP client connection
            self._connection = streamablehttp_client(self.config.server_url, headers=headers)
            self._streams = await self._connection.__aenter__()
            read_stream, write_stream, _ = self._streams
            
            # Create and initialize the MCP session
            self.session = ClientSession(read_stream, write_stream)
            await self.session.__aenter__()
            await self.session.initialize()
            
            # Get the list of available tools using langchain-mcp-adapters
            await self._load_tools()
            
        except Exception as e:
            await self.disconnect()
            raise Exception(f"Failed to connect to MCP server at {self.config.server_url}: {e}")
    
    async def disconnect(self) -> None:
        """Disconnect from the MCP server."""
        if self.session:
            try:
                await self.session.__aexit__(None, None, None)
            except Exception:
                pass
            self.session = None
        
        if hasattr(self, '_connection') and self._connection:
            try:
                await self._connection.__aexit__(None, None, None)
            except Exception:
                pass
    
    async def _load_tools(self) -> None:
        """Load available tools from the MCP server using langchain-mcp-adapters."""
        if not self.session:
            raise Exception("Not connected to MCP server")
        
        try:
            # Use langchain-mcp-adapters to load tools
            self.tools = await load_mcp_tools(self.session)
        except Exception as e:
            raise Exception(f"Failed to load tools from MCP server: {e}")
    
    def get_tools(self) -> List[BaseTool]:
        """Get the list of available LangChain tools."""
        return self.tools
    
    def get_tools_as_dict(self) -> List[Dict[str, Any]]:
        """Get the list of available tools as dictionaries for compatibility."""
        tools_dict = []
        for tool in self.tools:
            tools_dict.append({
                "name": tool.name,
                "description": tool.description,
                "inputSchema": getattr(tool, "args_schema", {})
            })
        return tools_dict
    
    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool using LangChain's tool interface."""
        if not self.tools:
            raise Exception("No tools available")
        
        # Find the tool by name
        tool = None
        for t in self.tools:
            if t.name == name:
                tool = t
                break
        
        if not tool:
            raise Exception(f"Tool '{name}' not found")
        
        try:
            # Call the tool using LangChain's interface
            result = await tool.ainvoke(arguments)
            
            # If result is a string, wrap it in a dict
            if isinstance(result, str):
                try:
                    # Try to parse as JSON
                    return json.loads(result)
                except json.JSONDecodeError:
                    # If not JSON, return as plain text
                    return {"result": result}
            elif isinstance(result, dict):
                return result
            else:
                return {"result": str(result)}
        
        except Exception as e:
            raise Exception(f"Failed to call tool '{name}': {e}")
    
    def has_tool(self, name: str) -> bool:
        """Check if a tool is available."""
        return any(tool.name == name for tool in self.tools)
    
    def get_tool_by_name(self, name: str) -> Optional[BaseTool]:
        """Get a tool by name."""
        for tool in self.tools:
            if tool.name == name:
                return tool
        return None 