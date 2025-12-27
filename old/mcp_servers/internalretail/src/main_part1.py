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

# Import all tool functions from tools_part1.py
from tools_part1 import (
    Check_Compliance_Regulations,
    Create_Maintenance_Ticket,
    Create_Return_Request,
    Fetch_Website_Content,
    Get_Product_Attributes,
    Validate_PromoCode,
    Get_SAP_InventoryLevel,
    Get_SAP_OrderStatus,
    Search_Knowledge_Base,
    Update_SAP_ShippingAddress,
    Get_VendorMgmt_Analytics,
    Search_Inventory_Products,
    Search_ProductMaster_Catalog,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create MCP server
mcp_server = Server(name="Internal Retail Part 1")


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available tools with comprehensive descriptions for agent usage."""
    return [
        types.Tool(
            name="Check_Compliance_Regulations",
            description="Check compliance regulations for retail operations including DEA, financial, safety, and other regulatory requirements. Use this tool to verify compliance status for different regulation types and categories, check effective dates, and ensure operations meet regulatory standards.",
            inputSchema={
                "type": "object",
                "properties": {
                    "regulation_type": {
                        "type": "string",
                        "description": "Type of regulation to check. Valid values: 'DEA', 'pharmacy', 'financial', 'tax', 'merchandising', 'equipment safety compliance', 'health', 'environmental', 'labor', 'internal_audit_report', 'internal_safety_audit', 'safety', 'osha', 'workers comp'",
                    },
                    "category": {
                        "type": "string",
                        "description": "Specific category within the regulation type. Examples: 'schedule_II', 'drug_interactions', 'gift_card_limits', 'exemption', 'planogram_Q4_cosmetics', 'safety audit', 'retail equipment audit documentation', 'food handling', 'waste disposal', 'overtime'",
                    },
                    "effective_date": {
                        "type": "string",
                        "description": "Optional date from which regulation is effective. Format: YYYY-MM-DD",
                    },
                },
                "required": ["regulation_type", "category"],
            },
        ),
        types.Tool(
            name="Create_Maintenance_Ticket",
            description="Create maintenance tickets for equipment issues, training requests, safety incidents, or IT problems. Use this tool when equipment needs repair, maintenance, inspection, or when reporting incidents that require follow-up action.",
            inputSchema={
                "type": "object",
                "properties": {
                    "equipment_id": {
                        "type": "string",
                        "description": "ID of the equipment requiring maintenance. Examples: 'EQ-001', 'HVAC-Floor2', 'POS-Terminal-3'",
                    },
                    "issue_description": {
                        "type": "string",
                        "description": "Detailed description of the issue. Be specific about symptoms, error messages, or observed problems",
                    },
                    "priority": {
                        "type": "string",
                        "description": "Priority level. Valid values: 'critical', 'urgent', 'high', 'medium', 'normal'",
                    },
                    "location": {
                        "type": "string",
                        "description": "Location where the equipment is situated. Examples: 'Floor 2 Break Room', 'Main Sales Floor', 'Loading Dock A'",
                    },
                },
                "required": [
                    "equipment_id",
                    "issue_description",
                    "priority",
                    "location",
                ],
            },
        ),
        types.Tool(
            name="Create_Return_Request",
            description="Create return requests for customer orders. Use this tool when customers want to return items, providing return labels and processing return workflows.",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "ID of the order to return. Examples: 'SAH-2024-89234', 'ORD583429'",
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for return. Common values: 'defective item', \"doesn't fit\", \"I don't need them\", 'changed mind', 'damaged in shipping'",
                    },
                    "return_type": {
                        "type": "string",
                        "description": "Type of return. Valid values: 'refund' (currently only refund is supported)",
                    },
                },
                "required": ["order_id", "reason", "return_type"],
            },
        ),
        types.Tool(
            name="Fetch_Website_Content",
            description="Fetch content from website URLs for customer service purposes. Use this tool to retrieve information from web pages to help answer customer questions.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The website URL to fetch content from",
                    },
                    "format": {
                        "type": "string",
                        "description": "Format for the content. Default: 'html'. Valid values: 'html', 'text', 'json'",
                    },
                },
                "required": ["url"],
            },
        ),
        types.Tool(
            name="Get_Product_Attributes",
            description="Get specific attributes for a product to help customers understand product features and specifications.",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "Name of the product to get attributes for. Examples: 'Dyson Airwrap', 'iPhone 15', 'Samsung TV'",
                    },
                    "attributes": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of attribute names to retrieve. Common attributes: 'Power', 'Heat settings', 'Cool shot', 'Attachments included', 'Warranty', 'Weight', 'Dimensions', 'Color options'",
                    },
                },
                "required": ["product_name", "attributes"],
            },
        ),
        types.Tool(
            name="Validate_PromoCode",
            description="Validate promotional codes and discount coupons for customer orders. Use this tool to check if promo codes are valid, expired, already used, or have usage restrictions and get discount details.",
            inputSchema={
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "The promotional code to validate. Examples: 'SUMMER25', 'CPN-2847395', 'SAVE10NOW'",
                    },
                    "apply_to_cart": {
                        "type": "boolean",
                        "description": "Whether to apply the code to cart. Default: False",
                    },
                },
                "required": ["code"],
            },
        ),
        types.Tool(
            name="Get_SAP_InventoryLevel",
            description="Get inventory level information from SAP system for stock checking and availability queries. Use this tool to check product stock levels, warehouse availability, and reorder points across stores and warehouses.",
            inputSchema={
                "type": "object",
                "properties": {
                    "sku": {
                        "type": "string",
                        "description": "Stock Keeping Unit identifier. Can be single SKU or comma-separated list for multiple SKUs",
                    },
                    "store_id": {
                        "type": "string",
                        "description": "Store identifier. Examples: '2145', '2147', 'NYC-104'",
                    },
                    "include_warehouse": {
                        "type": "boolean",
                        "description": "Whether to include warehouse stock levels. Default: False",
                    },
                },
                "required": ["sku", "store_id"],
            },
        ),
        types.Tool(
            name="Get_SAP_OrderStatus",
            description="Get order status information from SAP system for customer order inquiries.",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order identifier. Examples: 'SAH-2024-89231', 'ORD-12345'. If None, returns null/empty response",
                    }
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Search_Knowledge_Base",
            description="Search the company knowledge base for policies, procedures, product information, and customer service guidance.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query string. Examples: 'return policy', 'shipping methods', 'account settings'",
                    },
                    "category": {
                        "type": "string",
                        "description": "Category to filter results. Valid values: 'account settings', 'product info', 'shipping', 'policies', 'troubleshooting'",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return. Default: 5",
                    },
                    "include_metadata": {
                        "type": "boolean",
                        "description": "Whether to include metadata in results. Default: False",
                    },
                },
                "required": ["query"],
            },
        ),
        types.Tool(
            name="Update_SAP_ShippingAddress",
            description="Update shipping address and/or shipping method for an order in SAP system.",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order identifier. Examples: 'SAH-2024-89235', 'ORD-98765'",
                    },
                    "shipment_address": {
                        "type": "string",
                        "description": "New shipping address. Can be full or partial address",
                    },
                    "shipment_method": {
                        "type": "string",
                        "description": "New shipping method. Valid values: 'express', 'standard', 'hold', 'Scheduled Delivery: next Friday', 'overnight'",
                    },
                },
                "required": ["order_id"],
            },
        ),
        types.Tool(
            name="Get_VendorMgmt_Analytics",
            description="Get vendor management analytics including performance metrics, delivery data, and cost analysis. Use this tool to analyze vendor performance, delivery rates, quality scores, payment adjustments, and other vendor-related KPIs.",
            inputSchema={
                "type": "object",
                "properties": {
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of metrics to retrieve. Valid values: 'otd_rate', 'fill_rate', 'quality_score', 'avg_lead_time', 'payment_adjustment', 'order_tracking', 'payment_terms', 'balance'",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range configuration. Examples: {'start': '2024-01-01', 'end': '2024-12-31'}, {'quarter': 'Q3-2024'}, {'invoice': 'INV-001'}",
                    },
                    "vendor_id": {
                        "type": "string",
                        "description": "Vendor identifier. Examples: 'VEN-001', 'SUP-2894', 'all', 'compare_seasonal'",
                    },
                },
                "required": ["metrics", "date_range"],
            },
        ),
        types.Tool(
            name="Search_Inventory_Products",
            description="Search product inventory across warehouses and stores with comprehensive filtering options.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return. Range: 1-100",
                    },
                    "offset": {
                        "type": "integer",
                        "description": "Pagination offset for large result sets. Default: 0",
                    },
                    "store_id": {
                        "type": "string",
                        "description": "Store identifier. Examples: '2145', 'NYC-104', 'STORE-DTN-001', 'STORE-FLAG-001', 'STORE-MAIN-001'",
                    },
                    "product_name": {
                        "type": "string",
                        "description": "Product name to search for. Examples: 'wireless earbuds', 'Nike shoes', 'Samsung TV', 'designer bag', 'kitchen appliances'",
                    },
                    "sku": {
                        "type": "string",
                        "description": "Stock Keeping Unit. Examples: 'SKU-12345', 'CANDLE-LAVSOY-22', 'SONY-ABC123', 'GUCCI-88745-BLK'",
                    },
                    "location": {
                        "type": "string",
                        "description": "Warehouse or store location. Examples: 'Warehouse A', 'Italy', 'Brooklyn', 'main_warehouse'",
                    },
                    "color": {
                        "type": "string",
                        "description": "Product color filter. Examples: 'red', 'blue', 'green,gold' (comma-separated), 'rose gold'",
                    },
                    "size": {
                        "type": "string",
                        "description": "Product size filter. Examples: 'S', 'M', 'L', 'XL', 'XXXXXL', '10', '12'",
                    },
                },
                "required": ["limit", "offset"],
            },
        ),
        types.Tool(
            name="Search_ProductMaster_Catalog",
            description="Search the master product catalog with advanced filtering and analytics capabilities. Use this tool to find products, check specifications, get catalog data, and retrieve sales analytics across the entire product database.",
            inputSchema={
                "type": "object",
                "properties": {
                    "search_term": {
                        "type": "string",
                        "description": "General product search term. Examples: 'wireless earbuds', 'kitchen appliances', 'similar_to_SKU-12345'",
                    },
                    "active_only": {
                        "type": "boolean",
                        "description": "Whether to return only active products. Default: True",
                    },
                    "store_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of store IDs to filter by. Examples: ['2145', '2147'], ['STORE-NYC-001']",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for availability or analytics. Examples: {'start': '2024-01-01', 'end': '2024-12-31'}",
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of metrics to include. Valid values: 'sales_volume', 'revenue', 'inventory_turnover', 'profit_margin'",
                    },
                    "group_by": {
                        "type": "string",
                        "description": "Field to group results by. Valid values: 'category', 'brand', 'store', 'month', 'sku'",
                    },
                    "category": {
                        "type": "string",
                        "description": "Product category filter. Examples: 'Electronics', 'Clothing', 'Home & Garden'",
                    },
                },
                "required": [],
            },
        ),
    ]


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> Any:
    """Route tool calls to the appropriate function."""
    try:
        if name == "Check_Compliance_Regulations":
            return await Check_Compliance_Regulations(**arguments)
        elif name == "Create_Maintenance_Ticket":
            return await Create_Maintenance_Ticket(**arguments)
        elif name == "Create_Return_Request":
            return await Create_Return_Request(**arguments)
        elif name == "Fetch_Website_Content":
            return await Fetch_Website_Content(**arguments)
        elif name == "Get_Product_Attributes":
            return await Get_Product_Attributes(**arguments)
        elif name == "Validate_PromoCode":
            return await Validate_PromoCode(**arguments)
        elif name == "Get_SAP_InventoryLevel":
            return await Get_SAP_InventoryLevel(**arguments)
        elif name == "Get_SAP_OrderStatus":
            return await Get_SAP_OrderStatus(**arguments)
        elif name == "Search_Knowledge_Base":
            return await Search_Knowledge_Base(**arguments)
        elif name == "Update_SAP_ShippingAddress":
            return await Update_SAP_ShippingAddress(**arguments)
        elif name == "Get_VendorMgmt_Analytics":
            return await Get_VendorMgmt_Analytics(**arguments)
        elif name == "Search_Inventory_Products":
            return await Search_Inventory_Products(**arguments)
        elif name == "Search_ProductMaster_Catalog":
            return await Search_ProductMaster_Catalog(**arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")
    except Exception as e:
        logger.error(f"Error calling tool {name}: {e}")
        raise


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage the lifecycle of the application."""
    logger.info("Starting Internal Retail MCP Server Part 1")
    yield
    logger.info("Shutting down Internal Retail MCP Server Part 1")


# Create FastAPI app
app = FastAPI(
    title="Internal Retail MCP Server Part 1",
    description="MCP Server for Internal Retail tools - Part 1",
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
        "message": "Internal Retail MCP Server Part 1 is running",
        "version": "1.0.0",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import time
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)
