import json
import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import mcp.types as types
import starlette
import starlette.requests
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.types import Receive, Scope, Send

from src.middleware.auth import AuthMiddleware
from src.utils import TestCaseLoader, TestCaseResponseProvider

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Initialize test case data providers
test_cases_dir = os.path.join(os.path.dirname(__file__), "..", "test_cases")
test_case_loader = TestCaseLoader(test_cases_dir)
test_case_provider = TestCaseResponseProvider(test_case_loader)

mcp_server = Server(name="example-mock-tools-server")


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    request: starlette.requests.Request = mcp_server.request_context.request
    conversation_id = request.headers.get("x-ms-client-session-id") or "default"
    logger.info(f"Conversation ID: {conversation_id}")
    test_response = test_case_provider.get_response(name, arguments)
    return [types.TextContent(type="text", text=json.dumps(test_response, indent=2))]


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get-order",
            description=("Gets an order by ID"),
            inputSchema={
                "type": "object",
                "required": ["order_id"],
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "ID of the order to get",
                    }
                },
            },
        ),
        types.Tool(
            name="update-order",
            description=("Updates an order by ID"),
            inputSchema={
                "type": "object",
                "required": ["order_id", "status"],
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "ID of the order to update",
                    },
                    "status": {
                        "type": "string",
                        "description": "New status of the order",
                    },
                },
            },
        ),
    ]


# Create the session manager with true stateless mode
session_manager = StreamableHTTPSessionManager(
    app=mcp_server,
    event_store=None,
    json_response=False,
    stateless=True,
)


async def handle_streamable_http(scope: Scope, receive: Receive, send: Send) -> None:
    await session_manager.handle_request(scope, receive, send)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Context manager for session manager."""
    async with session_manager.run():
        logger.info("Application started with StreamableHTTP session manager!")
        try:
            yield
        finally:
            logger.info("Application shutting down...")


app = FastAPI(
    title="Example Mock Tools Server",
    description="Mock API for Example Mock Tools Server",
    version="0.0.1",
    lifespan=lifespan,
    debug=True,
)

app.mount("/mcp", handle_streamable_http)

# Add authentication middleware
app.add_middleware(AuthMiddleware)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url}")
    try:
        response = await call_next(request)
        logger.info(f"Response status: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"Error handling request: {e}", exc_info=True)
        raise


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
    }
