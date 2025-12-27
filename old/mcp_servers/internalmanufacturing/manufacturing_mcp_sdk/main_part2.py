#!/usr/bin/env python3
"""
Manufacturing MCP Server - Part 2
Main entry point using low-level MCP server implementation for Part 2 tools.
"""

import logging
import json
from contextlib import asynccontextmanager
from typing import Any, Dict

import mcp.server.lowlevel as mcp
import mcp.types as types
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.lowlevel.stdio import stdio_server
from mcp.server.models.initialization import InitializationOptions
from mcp.shared.session import StreamableHTTPSessionManager

# Import Part 2 tool functions
from .server_part2 import (
    get_azure_iot_analytics,
    query_wms_inventory,
    manage_ehs_compliance,
    query_scm_suppliers,
    update_mes_operations,
    calculate_operations_cost,
    query_scada_system_data,
)

from .tool_schemas_part2 import get_part2_tool_schemas

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize MCP server
mcp_server = mcp.Server("Manufacturing Intelligence MCP Part 2")

@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available Part 2 tools with their schemas."""
    return get_part2_tool_schemas()

@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[types.TextContent]:
    """Route tool calls to appropriate Part 2 functions."""
    
    try:
        # Part 2 Tools
        if name == "get_azure_iot_analytics":
            result = await get_azure_iot_analytics(**arguments)
        elif name == "query_wms_inventory":
            result = await query_wms_inventory(**arguments)
        elif name == "manage_ehs_compliance":
            result = await manage_ehs_compliance(**arguments)
        elif name == "query_scm_suppliers":
            result = await query_scm_suppliers(**arguments)
        elif name == "update_mes_operations":
            result = await update_mes_operations(**arguments)
        elif name == "calculate_operations_cost":
            result = await calculate_operations_cost(**arguments)
        elif name == "query_scada_system_data":
            result = await query_scada_system_data(**arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")
            
        # Convert result to JSON string for text content
        return [types.TextContent(type="text", text=json.dumps(result, default=str))]
        
    except Exception as e:
        logger.error(f"Error calling tool {name}: {str(e)}")
        return [types.TextContent(type="text", text=json.dumps({"error": str(e)}, default=str))]

# FastAPI app setup
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan."""
    logger.info("Starting Manufacturing Intelligence MCP Server Part 2")
    yield
    logger.info("Shutting down Manufacturing Intelligence MCP Server Part 2")

app = FastAPI(
    title="Manufacturing Intelligence MCP Server Part 2",
    description="MCP server implementation for manufacturing operations - Part 2 tools",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add request logging middleware
@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(f"{request.method} {request.url}")
    response = await call_next(request)
    return response

# Mount MCP server
session_manager = StreamableHTTPSessionManager(is_stateless=True)
mcp_server.set_session_manager(session_manager)
app.mount("/mcp", mcp_server.create_app(InitializationOptions()))

# Health check endpoints
@app.get("/")
async def root():
    return {"message": "Manufacturing Intelligence MCP Server Part 2", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

# Entry point for MCP stdio
async def main():
    async with stdio_server() as streams:
        await mcp_server.run(*streams, InitializationOptions())

if __name__ == "__main__":
    import asyncio
    asyncio.run(main()) 