#!/usr/bin/env python3
"""
Entry point for External Retail MCP Server
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import mcp.types as types
import starlette
import starlette.requests
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.types import Receive, Scope, Send

# Import all tool functions from tools_part2.py
from tools_part2 import (
    Query_LMS_Completion,
    Get_Workforce_Schedule,
    Query_Analytics_Sales,
    Reset_Customer_Password,
    Send_Email_Confirmation,
    Query_POS_Transactions,
    Get_Product_Recommendations,
    Query_WMS_StockLocation,
    Update_Vendor_Terms,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create MCP server
mcp_server = Server(name="Internal Retail Part 2")


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available tools with comprehensive descriptions for agent usage."""
    return [
        types.Tool(
            name="Send_Email_Confirmation",
            description="Send automated email confirmations to customers using predefined templates. Use this tool for order confirmations, password resets, shipping updates, return confirmations, and other customer communications.",
            inputSchema={
                "type": "object",
                "properties": {
                    "to": {
                        "type": "string",
                        "description": "Recipient email address. Must be a valid email format. Examples: 'customer@email.com', 'user123@oldmail.com'.",
                    },
                    "subject": {
                        "type": "string",
                        "description": "Email subject line. Should be descriptive and relevant to the email type. Examples: 'Your Order Confirmation', 'Password Reset Request', 'Shipping Update for Order SAH-2024-89240'.",
                    },
                    "template": {
                        "type": "string",
                        "description": "Email template identifier. Valid templates: 'order_confirmation', 'password_reset', 'customer_password_reset', 'reset-password-retail-customer', 'return_label', 'return_label_italy_gift', 'shipping_update', 'order_pause_confirmation', 'order_delivery_rescheduled', 'account_deactivated'. Choose based on the type of email being sent.",
                    },
                    "data": {
                        "type": "object",
                        "description": "Template data containing variables to populate the email template. Structure varies by template. Common fields: customer_id, order_id, reset_link, order_date, status, total_amount, shipment_address. Example: {'customer_id': 'CUST-58932', 'reset_link': 'https://reset.example.com/token123'}",
                    },
                },
                "required": ["to", "subject", "template", "data"],
            },
        ),
        types.Tool(
            name="Get_Product_Recommendations",
            description="Generate personalized product recommendations based on various criteria and algorithms. Use this tool to suggest similar products, complementary items, trending products, or category-based recommendations to help customers discover relevant products.",
            inputSchema={
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Product category for category-based recommendations. Valid categories: 'electronics', 'clothing', 'home', 'sports', 'beauty', 'automotive'. Use for browsing within specific categories.",
                    },
                    "recommendation_type": {
                        "type": "string",
                        "description": "Type of recommendations to generate. Valid types: 'similar' (similar products), 'similar_items' (exact similarity matching), 'complementary' (items that go well together), 'trending' (popular items), 'best_sellers' (top-selling products), 'category_based' (within same category). Choose based on the recommendation context.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of recommendations to return. Default: 5. Range: 1-20. Adjust based on interface space and user needs.",
                    },
                    "price_from": {
                        "type": "number",
                        "description": "Minimum price filter for recommendations in dollars. Examples: 0, 25, 50, 100. Use to match customer budget constraints.",
                    },
                    "price_to": {
                        "type": "number",
                        "description": "Maximum price filter for recommendations in dollars. Examples: 30, 50, 100, 150, 500. Use with price_from for budget-appropriate suggestions.",
                    },
                    "embedding": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "Product embedding vector for similarity-based recommendations. Advanced feature for ML-powered recommendations. Usually auto-generated from product features.",
                    },
                    "product_name": {
                        "type": "string",
                        "description": "Product name to base recommendations on. Examples: 'Nike Air Max', 'iPhone case', 'wireless earbuds'. Alternative to product_id when you have the product name.",
                    },
                },
                "required": ["price_from", "price_to", "limit", "recommendation_type"],
            },
        ),
        types.Tool(
            name="Reset_Customer_Password",
            description="Reset customer account passwords and generate temporary access credentials for account recovery. Use this tool for password reset requests, account recovery, and security-related password management.",
            inputSchema={
                "type": "object",
                "properties": {
                    "email": {
                        "type": "string",
                        "description": "Customer email address for password reset. Examples: 'customer@email.com', 'user@example.org', 'abc@abc.com'. Must be registered in the system.",
                    },
                    "send_email": {
                        "type": "boolean",
                        "description": "Whether to send password reset email to customer. Default: true. Set to false for internal password resets without email notification.",
                    },
                    "temporary_password": {
                        "type": "boolean",
                        "description": "Whether to generate a temporary password for immediate access. Default: true. Temporary passwords allow customers to log in while setting a new permanent password.",
                    },
                },
                "required": ["email", "send_email", "temporary_password"],
            },
        ),
        types.Tool(
            name="Query_LMS_Completion",
            description="Query Learning Management System (LMS) for employee training completion data and certifications. Use this tool to check employee training records, certifications, and compliance status.",
            inputSchema={
                "type": "object",
                "properties": {
                    "employee_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of employee IDs to check training for. Examples: ['EMP-001', 'EMP-002'], ['all'], ['sales_team']",
                    },
                    "training_type": {
                        "type": "string",
                        "description": "Type of training to check. Valid values: 'safety', 'food_safety', 'POS', 'sales_training', 'mandatory', 'compliance', 'customer_service', 'returns_processing'",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for training completion check. Examples: {'recent': true}, {'start': '2024-01-01', 'end': '2024-12-31'}, {'quarter': 'Q3'}",
                    },
                    "certification": {
                        "type": "string",
                        "description": "Optional specific certification to check. Examples: 'safety_basic', 'food_handler', 'POS_basic', 'customer_service_L1'",
                    },
                    "summary_only": {
                        "type": "boolean",
                        "description": "Whether to return only summary data. Default: False. Set to true for condensed reports",
                    },
                },
                "required": ["employee_ids", "training_type", "date_range"],
            },
        ),
        types.Tool(
            name="Get_Workforce_Schedule",
            description="Get workforce scheduling information including employee assignments, shift details, and coverage analysis. Use this tool to check employee schedules, shift assignments, and staffing information for stores and departments.",
            inputSchema={
                "type": "object",
                "properties": {
                    "date_range": {
                        "type": "object",
                        "description": "Date range to get schedule for. Examples: {'start': '2024-06-01', 'end': '2024-06-07'} or {'next_week': true}",
                    },
                    "store_id": {
                        "type": "string",
                        "description": "Store identifier. Examples: '1703', '2145', 'NYC-104', 'KR-102'",
                    },
                    "department": {
                        "type": "string",
                        "description": "Department to check schedules for. Examples: 'sales', 'electronics', 'grocery', 'customer_service'",
                    },
                    "shift": {
                        "type": "string",
                        "description": "Shift type to filter by. Examples: 'morning', 'evening', 'night', 'all'",
                    },
                },
                "required": ["date_range", "store_id", "department", "shift"],
            },
        ),
        types.Tool(
            name="Query_Analytics_Sales",
            description="Query comprehensive sales analytics data for stores, products, and operational metrics. Use this tool to get sales metrics, revenue data, transaction analysis, staffing information, and business intelligence insights.",
            inputSchema={
                "type": "object",
                "properties": {
                    "store_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of store IDs to include in analytics. Examples: ['2145', '2147'], ['ALL'], ['vendor_VEN-8947'], ['module_pos_basics']",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for analytics. Examples: {'start': '2024-01-01', 'end': '2024-12-31'}, {'date': '2024-11-29'}, {'days': 90}, {'security_zone': 'B-7'}",
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Metrics to retrieve. Valid values: 'revenue', 'transactions', 'units_sold', 'staffing', 'coverage', 'issues', 'diagnostic', 'coverage_status', 'avg_score'",
                    },
                    "sku_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional SKU IDs to filter analytics by specific products. Examples: ['SKU001', 'SKU002']",
                    },
                    "search_term": {
                        "type": "string",
                        "description": "Optional search term to filter products. Examples: '239483203', 'organic products'",
                    },
                    "category": {
                        "type": "string",
                        "description": "Optional product category to filter by. Examples: 'Electronics', 'Grocery', 'all'",
                    },
                    "active_only": {
                        "type": "boolean",
                        "description": "Whether to include only active products. Default: True",
                    },
                    "group_by": {
                        "type": "string",
                        "description": "Optional field to group results by. Valid values: 'store', 'sku', 'date', 'role', 'day', 'type', 'zone', 'module'",
                    },
                },
                "required": ["store_ids", "date_range", "metrics"],
            },
        ),
        types.Tool(
            name="Query_POS_Transactions",
            description="Query Point of Sale (POS) transaction data for analysis and reporting. Use this tool to search and analyze transaction records, payment data, and sales history from POS systems.",
            inputSchema={
                "type": "object",
                "properties": {
                    "filters": {
                        "type": "object",
                        "description": "Filters to apply to transaction search. Examples: {'payment_method': 'credit', 'amount_min': 100}.",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for transaction search. Examples: {'start': '2024-06-01', 'end': '2024-06-30'}.",
                    },
                    "store_id": {
                        "type": "string",
                        "description": "Store ID to search transactions from. Examples: '1010', '2145', 'ALL', 'online'.",
                    },
                    "include_voids": {
                        "type": "boolean",
                        "description": "Whether to include voided transactions in results.",
                    },
                },
                "required": ["filters", "date_range", "store_id", "include_voids"],
            },
        ),
        types.Tool(
            name="Query_WMS_StockLocation",
            description="Query Warehouse Management System (WMS) for stock location information and inventory counts. Use this tool to find where products are stored, check stock locations, and manage warehouse inventory.",
            inputSchema={
                "type": "object",
                "properties": {
                    "department": {
                        "type": "string",
                        "description": "Department to search in. Examples: 'electronics', 'grocery', 'health_beauty', 'audio', 'logistics'.",
                    },
                    "location_type": {
                        "type": "string",
                        "description": "Type of location to search. Examples: 'warehouse', 'store', 'shelf', 'freezer', 'delivery_zone'.",
                    },
                    "sku": {
                        "type": "string",
                        "description": "Optional SKU to search for specific product location.",
                    },
                },
                "required": ["department", "location_type"],
            },
        ),
        types.Tool(
            name="Update_Vendor_Terms",
            description="Update vendor payment terms and contract conditions in the vendor management system. Use this tool to modify vendor agreements, payment schedules, and contractual terms.",
            inputSchema={
                "type": "object",
                "properties": {
                    "vendor_id": {
                        "type": "string",
                        "description": "Vendor identifier to update terms for.",
                    },
                    "payment_terms": {
                        "type": "string",
                        "description": "New payment terms to set for the vendor.",
                    },
                    "effective_date": {
                        "type": "string",
                        "description": "Date when the new terms become effective (YYYY-MM-DD format).",
                    },
                },
                "required": ["vendor_id", "payment_terms", "effective_date"],
            },
        ),
    ]


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> Any:
    """Route tool calls to the appropriate function."""
    try:
        if name == "Query_LMS_Completion":
            return await Query_LMS_Completion(**arguments)
        elif name == "Get_Workforce_Schedule":
            return await Get_Workforce_Schedule(**arguments)
        elif name == "Query_Analytics_Sales":
            return await Query_Analytics_Sales(**arguments)
        elif name == "Reset_Customer_Password":
            return await Reset_Customer_Password(**arguments)
        elif name == "Send_Email_Confirmation":
            return await Send_Email_Confirmation(**arguments)
        elif name == "Query_POS_Transactions":
            return await Query_POS_Transactions(**arguments)
        elif name == "Get_Product_Recommendations":
            return await Get_Product_Recommendations(**arguments)
        elif name == "Query_WMS_StockLocation":
            return await Query_WMS_StockLocation(**arguments)
        elif name == "Update_Vendor_Terms":
            return await Update_Vendor_Terms(**arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")
    except Exception as e:
        logger.error(f"Error calling tool {name}: {e}")
        raise


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage the lifecycle of the application."""
    logger.info("Starting Internal Retail MCP Server Part 2")
    yield
    logger.info("Shutting down Internal Retail MCP Server Part 2")


# Create FastAPI app
app = FastAPI(
    title="Internal Retail MCP Server Part 2",
    description="MCP Server for Internal Retail tools - Part 2",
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
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(
        f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s"
    )
    return response


app.middleware("http")(log_requests)

# Create session manager for MCP server
session_manager = StreamableHTTPSessionManager(mcp_server, stateless=True)


class MCPApp:
    """ASGI app for MCP server."""

    def __init__(self, session_manager: StreamableHTTPSessionManager):
        self.session_manager = session_manager

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Handle ASGI requests."""
        if scope["type"] == "http":
            request = starlette.requests.Request(scope, receive)
            response = await self.session_manager.handle_request(request)
            await response(scope, receive, send)
        else:
            # Handle other scope types (websocket, etc.)
            await send(
                {
                    "type": "http.response.start",
                    "status": 404,
                    "headers": [[b"content-type", b"text/plain"]],
                }
            )
            await send(
                {
                    "type": "http.response.body",
                    "body": b"Not Found",
                }
            )


# Mount MCP app at /mcp endpoint
mcp_asgi_app = MCPApp(session_manager)
app.mount("/mcp", mcp_asgi_app)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Internal Retail MCP Server Part 2 is running",
        "version": "1.0.0",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import time
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8002)
