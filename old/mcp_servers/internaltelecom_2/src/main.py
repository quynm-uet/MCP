#!/usr/bin/env python3
"""
Entry point for Internal Telecom MCP Server - Combined Parts
"""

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

# Import the main modules for both parts
from . import main_part1, main_part2

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create MCP server
mcp_server = Server(name="Internal Telecom Combined")


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available tools from both parts with comprehensive descriptions for agent usage."""
    try:
        # Get tools from both parts
        part1_tools = await main_part1.list_tools()
        part2_tools = await main_part2.list_tools()

        # Combine the tools
        combined_tools = part1_tools + part2_tools

        logger.info(
            f"Combined {len(part1_tools)} tools from Part 1 and {len(part2_tools)} tools from Part 2"
        )
        return combined_tools
    except Exception as e:
        logger.error(f"Error listing tools: {e}")
        raise


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Route tool calls to the appropriate part based on tool name."""
    try:
        # Get tools from both parts to determine which part handles this tool
        part1_tools = await main_part1.list_tools()
        part2_tools = await main_part2.list_tools()

        part1_tool_names = {tool.name for tool in part1_tools}
        part2_tool_names = {tool.name for tool in part2_tools}

        if name in part1_tool_names:
            # Call the main_part1 call_tool function
            result = await main_part1.call_tool(name, arguments)
        elif name in part2_tool_names:
            # Call the main_part2 call_tool function
            result = await main_part2.call_tool(name, arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")

        # Convert result to TextContent format
        if isinstance(result, list) and all(
            isinstance(item, types.TextContent) for item in result
        ):
            return result
        else:
            text = (
                json.dumps(result, indent=2)
                if not isinstance(result, str)
                else str(result)
            )
            return [types.TextContent(type="text", text=text)]

    except Exception as e:
        logger.error(f"Error calling tool {name}: {e}")
        return [
            types.TextContent(
                type="text",
                text=json.dumps({"error": f"Tool execution error: {str(e)}"}),
            )
        ]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage the lifecycle of the application."""
    async with session_manager.run():
        logger.info("Starting Internal Telecom MCP Server - Combined Parts")
        try:
            yield
        finally:
            logger.info("Shutting down Internal Telecom MCP Server - Combined Parts")


# Create FastAPI app
app = FastAPI(
    title="Internal Telecom MCP Server - Combined",
    description="MCP Server for Internal Telecom tools - Combined Parts 1 and 2",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def log_requests(request: Request, call_next):
    """Log incoming requests."""
    import time

    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(
        f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s"
    )
    return response


app.middleware("http")(log_requests)

# Create session manager for MCP server
session_manager = StreamableHTTPSessionManager(
    app=mcp_server,
    event_store=None,
    json_response=False,
    stateless=True,
)


async def handle_streamable_http(scope: Scope, receive: Receive, send: Send) -> None:
    """Handle MCP requests."""
    await session_manager.handle_request(scope, receive, send)


# Mount MCP app at /mcp endpoint
app.mount("/mcp", handle_streamable_http)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Internal Telecom MCP Server - Combined Parts is running",
        "version": "1.0.0",
        "parts": {
            "part1": "Logistics capacity, service outages, TMF compliance, network element configuration, dispatch tickets, ServiceNow tickets, LMS enrollment, analytics reports, CRM customer info, LMS progress, fiber diagnostics, and tower status tools",
            "part2": "Workforce availability, workforce scheduling, billing system queries, HR records, network metrics KPIs, SAP inventory, Splunk logs, ML forecasting, product catalog search, and notification tools",
        },
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


def main():
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)


if __name__ == "__main__":
    main()
