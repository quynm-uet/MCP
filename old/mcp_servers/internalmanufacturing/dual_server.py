#!/usr/bin/env python3
"""
Manufacturing MCP Dual Server with StreamableHTTPSessionManager
Maintains two separate server parts with independent routing
"""

import asyncio
import json
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import mcp.types as types
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.types import Receive, Scope, Send

# Import server parts
from manufacturing_mcp_sdk import server_part1, server_part2
from manufacturing_mcp_sdk.tool_schemas_part1 import get_part1_tool_schemas
from manufacturing_mcp_sdk.tool_schemas_part2 import get_part2_tool_schemas

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Create two separate MCP servers
mcp_server_part1 = Server(name="manufacturing-mcp-part1")
mcp_server_part2 = Server(name="manufacturing-mcp-part2")


# Part 1 Tool Handlers
@mcp_server_part1.call_tool()
async def call_tool_part1(name: str, arguments: dict) -> list[types.TextContent]:
    """Handle tool calls for Part 1."""
    try:
        # Route to server_part1
        result = await server_part1.mcp.call_tool(name, arguments)

        # Convert result to TextContent format
        if isinstance(result, list):
            content_list = []
            for item in result:
                if hasattr(item, "text"):
                    content_list.append(types.TextContent(type="text", text=item.text))
                else:
                    text = (
                        json.dumps(item, indent=2)
                        if not isinstance(item, str)
                        else str(item)
                    )
                    content_list.append(types.TextContent(type="text", text=text))
            return content_list
        else:
            text = (
                json.dumps(result, indent=2)
                if not isinstance(result, str)
                else str(result)
            )
            return [types.TextContent(type="text", text=text)]

    except Exception as e:
        logger.error(f"Error calling Part 1 tool {name}: {e}")
        return [
            types.TextContent(
                type="text",
                text=json.dumps({"error": f"Tool execution error: {str(e)}"}),
            )
        ]


@mcp_server_part1.list_tools()
async def list_tools_part1() -> list[types.Tool]:
    """List tools for Part 1."""
    return get_part1_tool_schemas()


# Part 2 Tool Handlers
@mcp_server_part2.call_tool()
async def call_tool_part2(name: str, arguments: dict) -> list[types.TextContent]:
    """Handle tool calls for Part 2."""
    try:
        # Route to server_part2
        result = await server_part2.mcp.call_tool(name, arguments)

        # Convert result to TextContent format
        if isinstance(result, list):
            content_list = []
            for item in result:
                if hasattr(item, "text"):
                    content_list.append(types.TextContent(type="text", text=item.text))
                else:
                    text = (
                        json.dumps(item, indent=2)
                        if not isinstance(item, str)
                        else str(item)
                    )
                    content_list.append(types.TextContent(type="text", text=text))
            return content_list
        else:
            text = (
                json.dumps(result, indent=2)
                if not isinstance(result, str)
                else str(result)
            )
            return [types.TextContent(type="text", text=text)]

    except Exception as e:
        logger.error(f"Error calling Part 2 tool {name}: {e}")
        return [
            types.TextContent(
                type="text",
                text=json.dumps({"error": f"Tool execution error: {str(e)}"}),
            )
        ]


@mcp_server_part2.list_tools()
async def list_tools_part2() -> list[types.Tool]:
    """List tools for Part 2."""
    return get_part2_tool_schemas()


# Create session managers for both parts
session_manager_part1 = StreamableHTTPSessionManager(
    app=mcp_server_part1,
    event_store=None,
    json_response=False,
    stateless=True,
)

session_manager_part2 = StreamableHTTPSessionManager(
    app=mcp_server_part2,
    event_store=None,
    json_response=False,
    stateless=True,
)

# Global variables to track running tasks
session_task_part1 = None
session_task_part2 = None
session_ready_part1 = asyncio.Event()
session_ready_part2 = asyncio.Event()


async def run_session_manager_part1():
    """Run session manager for Part 1 in the background."""
    global session_task_part1
    try:
        async with session_manager_part1.run():
            logger.info("Part 1 session manager is running")
            session_ready_part1.set()  # Signal that session manager is ready
            # Keep the session manager alive
            while True:
                await asyncio.sleep(1)
    except asyncio.CancelledError:
        logger.info("Part 1 session manager cancelled")
        session_ready_part1.clear()
        raise
    except Exception as e:
        logger.error(f"Part 1 session manager error: {e}")
        session_ready_part1.clear()
        raise


async def run_session_manager_part2():
    """Run session manager for Part 2 in the background."""
    global session_task_part2
    try:
        async with session_manager_part2.run():
            logger.info("Part 2 session manager is running")
            session_ready_part2.set()  # Signal that session manager is ready
            # Keep the session manager alive
            while True:
                await asyncio.sleep(1)
    except asyncio.CancelledError:
        logger.info("Part 2 session manager cancelled")
        session_ready_part2.clear()
        raise
    except Exception as e:
        logger.error(f"Part 2 session manager error: {e}")
        session_ready_part2.clear()
        raise


# Request handlers for both parts
async def handle_streamable_http_part1(
    scope: Scope, receive: Receive, send: Send
) -> None:
    """Handle Part 1 requests."""
    # Wait for session manager to be ready
    await session_ready_part1.wait()
    await session_manager_part1.handle_request(scope, receive, send)


async def handle_streamable_http_part2(
    scope: Scope, receive: Receive, send: Send
) -> None:
    """Handle Part 2 requests."""
    # Wait for session manager to be ready
    await session_ready_part2.wait()
    await session_manager_part2.handle_request(scope, receive, send)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Context manager for application lifecycle."""
    global session_task_part1, session_task_part2

    logger.info("Starting dual server with StreamableHTTP session managers!")

    # Clear the ready events
    session_ready_part1.clear()
    session_ready_part2.clear()

    # Start session managers as background tasks
    session_task_part1 = asyncio.create_task(run_session_manager_part1())
    session_task_part2 = asyncio.create_task(run_session_manager_part2())

    # Wait for both session managers to be ready
    await asyncio.gather(
        session_ready_part1.wait(), session_ready_part2.wait(), return_exceptions=True
    )
    logger.info("Both session managers are ready!")

    try:
        yield
    finally:
        logger.info("Dual server shutting down...")
        # Clear ready events
        session_ready_part1.clear()
        session_ready_part2.clear()

        # Cancel session manager tasks
        if session_task_part1:
            session_task_part1.cancel()
            try:
                await session_task_part1
            except asyncio.CancelledError:
                pass
        if session_task_part2:
            session_task_part2.cancel()
            try:
                await session_task_part2
            except asyncio.CancelledError:
                pass


# Create FastAPI app
app = FastAPI(
    title="Manufacturing MCP Dual Server",
    description="Manufacturing Intelligence MCP Server with dual endpoints",
    version="1.0.0",
    lifespan=lifespan,
    debug=True,
)

# Mount both parts at their respective endpoints
app.mount("/im/part1", handle_streamable_http_part1)
app.mount("/im/part2", handle_streamable_http_part2)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests."""
    logger.info(f"Incoming request: {request.method} {request.url}")
    try:
        response = await call_next(request)
        logger.info(f"Response status: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"Error handling request: {e}", exc_info=True)
        raise


@app.get("/")
async def root():
    """Root endpoint showing server status."""
    return {
        "service": "Manufacturing MCP Dual Server",
        "version": "1.0.0",
        "status": "running",
        "parts": {
            "part1": {
                "endpoint": "/im/part1/",
                "description": "Production, quality, maintenance, analytics, and knowledge management tools",
            },
            "part2": {
                "endpoint": "/im/part2/",
                "description": "IoT, inventory, compliance, and supplier management tools",
            },
        },
    }


@app.get("/health")
async def health() -> dict:
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "manufacturing-mcp-dual-server",
        "version": "1.0.0",
    }


if __name__ == "__main__":
    import uvicorn
    import os

    # Get configuration from environment
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8080"))

    logger.info(f"Starting Manufacturing MCP Dual Server on {host}:{port}")
    logger.info("Part 1 endpoint: /im/part1/")
    logger.info("Part 2 endpoint: /im/part2/")

    uvicorn.run(app, host=host, port=port, log_level="info")
