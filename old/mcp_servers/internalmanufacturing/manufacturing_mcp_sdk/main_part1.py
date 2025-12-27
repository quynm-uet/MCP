#!/usr/bin/env python3
"""
Manufacturing MCP Server - Part 1
Main entry point using low-level MCP server implementation for Part 1 tools.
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

# Import Part 1 tool functions
from .server_part1 import (
    get_mes_production_data,
    manage_sap_production,
    get_sap_material_master,
    analyze_quality_data,
    execute_maximo_maintenance,
    generate_analytics_reports,
    search_sharepoint_knowledge,
    send_notifications,
    analyze_spc_trends,
    analyze_qms_quality,
    generate_powerbi_dashboard,
    analyze_mttr_mtbf,
    send_teams_notification,
)

from .tool_schemas_part1 import get_part1_tool_schemas

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize MCP server
mcp_server = mcp.Server("Manufacturing Intelligence MCP Part 1")

@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available Part 1 tools with their schemas."""
    return get_part1_tool_schemas()

@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[types.TextContent]:
    """Route tool calls to appropriate Part 1 functions."""
    
    try:
        # Part 1 Tools
        if name == "get_mes_production_data":
            result = await get_mes_production_data(**arguments)
        elif name == "manage_sap_production":
            result = await manage_sap_production(**arguments)
        elif name == "get_sap_material_master":
            result = await get_sap_material_master(**arguments)
        elif name == "analyze_quality_data":
            result = await analyze_quality_data(**arguments)
        elif name == "execute_maximo_maintenance":
            result = await execute_maximo_maintenance(**arguments)
        elif name == "generate_analytics_reports":
            result = await generate_analytics_reports(**arguments)
        elif name == "search_sharepoint_knowledge":
            result = await search_sharepoint_knowledge(**arguments)
        elif name == "send_notifications":
            result = await send_notifications(**arguments)
        elif name == "analyze_spc_trends":
            result = await analyze_spc_trends(**arguments)
        elif name == "analyze_qms_quality":
            result = await analyze_qms_quality(**arguments)
        elif name == "generate_powerbi_dashboard":
            result = await generate_powerbi_dashboard(**arguments)
        elif name == "analyze_mttr_mtbf":
            result = await analyze_mttr_mtbf(**arguments)
        elif name == "send_teams_notification":
            result = await send_teams_notification(**arguments)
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
    logger.info("Starting Manufacturing Intelligence MCP Server Part 1")
    yield
    logger.info("Shutting down Manufacturing Intelligence MCP Server Part 1")

app = FastAPI(
    title="Manufacturing Intelligence MCP Server Part 1",
    description="MCP server implementation for manufacturing operations - Part 1 tools",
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
    return {"message": "Manufacturing Intelligence MCP Server Part 1", "status": "running"}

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