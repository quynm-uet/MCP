import asyncio
import json
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import mcp.types as types
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.types import Receive, Scope, Send

from src.common.auth import JWTAuthMiddleware, get_current_user
from src.first_server import mcp as first_server
from src.second_server import mcp as second_server

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

first_mcp_server = Server(name="external-manufacturing-mcp-part-1")
second_mcp_server = Server(name="external-manufacturing-mcp-part-2")


@first_mcp_server.call_tool()
async def call_first_server_tool(name: str, arguments: dict) -> list[types.TextContent]:
    try:
        result = await first_server.call_tool(name, arguments)
        if isinstance(result, list):
            content_list = []
            for item in result:
                if hasattr(item, "text"):
                    content_list.append(types.TextContent(type="text", text=item.text))
                else:
                    text = json.dumps(item, indent=2) if not isinstance(item, str) else str(item)
                    content_list.append(types.TextContent(type="text", text=text))
            return content_list
        else:
            text = json.dumps(result, indent=2) if not isinstance(result, str) else str(result)
            return [types.TextContent(type="text", text=text)]
    except Exception as e:
        logger.error(f"Error calling first server tool {name}: {e}")
        return [types.TextContent(type="text", text=json.dumps({"error": f"Tool execution error: {str(e)}"}))]


@first_mcp_server.list_tools()
async def list_first_server_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_order_status",
            description="Get the status of an order in SAP.",
            inputSchema={
                "type": "object",
                "required": ["order_id"],
                "properties": {
                    "order_id": {"type": "string", "description": "Order ID in the format PO-YYYY-NNNNN"},
                    "include_history": {"type": "boolean", "description": "Include order history", "default": False},
                    "include_holds": {"type": "boolean", "description": "Include order holds", "default": False},
                    "plant_code": {"type": "string", "description": "Plant code", "nullable": True},
                },
            },
        ),
        types.Tool(
            name="get_real_time_production_progress",
            description="Get real-time production progress of an order from Azure IoT Hub.",
            inputSchema={
                "type": "object",
                "required": ["order_id"],
                "properties": {
                    "order_id": {"type": "string", "description": "Order ID in the format PO-YYYY-NNNNN"},
                    "plant": {"type": "string", "description": "Plant location", "nullable": True},
                    "include_oee": {"type": "boolean", "description": "Include OEE metrics", "default": False},
                    "work_center": {"type": "string", "description": "Work center", "nullable": True},
                },
            },
        ),
        types.Tool(
            name="get_shipment_tracking",
            description="Get shipment tracking information from TMS.",
            inputSchema={
                "type": "object",
                "required": ["order_id"],
                "properties": {
                    "order_id": {"type": "string", "description": "Order ID to track"},
                    "reference": {"type": "string", "description": "Reference type: one of ['order', 'tracking', 'container', 'bol']", "default": "tracking"},
                    "carrier_code": {"type": "string", "description": "SCAC code of the carrier", "nullable": True},
                    "include_pod": {"type": "boolean", "description": "Include proof of delivery", "default": False},
                    "include_customs": {"type": "boolean", "description": "Include customs information", "default": False},
                },
            },
        ),
        types.Tool(
            name="post_servicenow_rma",
            description="Post ServiceNow RMA information.",
            inputSchema={
                "type": "object",
                "required": ["order_id", "case_type"],
                "properties": {
                    "order_id": {"type": "string", "description": "Order ID in the format PO-YYYY-NNNNN"},
                    "case_type": {"type": "string", "description": "Case type"},
                    "case_id": {"type": "string", "description": "Case ID", "nullable": True},
                    "items": {"type": "array", "items": {"type": "object"}, "description": "List of items", "default": []},
                    "reason": {"type": "string", "description": "Reason", "nullable": True},
                    "priority": {"type": "string", "description": "Priority", "nullable": True},
                },
            },
        ),
        types.Tool(
            name="get_sharepoint_product_catalog",
            description="Search the SharePoint product catalog.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "query": {"type": "string", "description": "Search query for product ID or name", "nullable": True},
                    "model": {"type": "string", "description": "Model of the product", "nullable": True},
                    "type": {"type": "string", "description": "Type of the product", "nullable": True},
                    "material": {"type": "string", "description": "Material of the product", "nullable": True},
                    "base_part": {"type": "string", "description": "Base part of the product", "nullable": True},
                },
            },
        ),
        types.Tool(
            name="get_plm_recommendations",
            description="Get PLM recommendations from Windchill.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "part_number": {"type": "string", "description": "Part number", "nullable": True},
                    "spec_category": {"type": "string", "description": "Specification category (mechanical, electrical, etc.)", "nullable": True},
                    "include_bom": {"type": "boolean", "description": "Include Bill of Materials", "default": False},
                    "cad_format": {"type": "string", "description": "CAD format (STEP, IGES, PDF, DWG)", "nullable": True},
                    "product_id": {"type": "string", "description": "Product ID", "nullable": True},
                    "spec_type": {"type": "string", "description": "Specification type", "nullable": True},
                    "revision": {"type": "string", "description": "Revision of the specification", "default": "latest"},
                },
            },
        ),
        types.Tool(
            name="get_check_qms_compliance",
            description="Check QMS compliance in Azure Cosmos DB.",
            inputSchema={
                "type": "object",
                "required": ["part"],
                "properties": {
                    "part": {"anyOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}], "description": "Part number(s) as string or list"},
                    "standard": {"anyOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}], "description": "Standard(s) as string or list", "nullable": True},
                    "scope": {"type": "string", "description": "Scope", "nullable": True},
                },
            },
        ),
        types.Tool(
            name="get_ms_dynamics_wms_inventory",
            description="Get MS Dynamics WMS inventory.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "sku": {"anyOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}], "description": "SKU(s) as string or list", "nullable": True},
                    "warehouse": {"type": "string", "description": "Warehouse name", "nullable": True},
                    "include_incoming": {"type": "boolean", "description": "Include incoming inventory", "default": False},
                    "include_vmi": {"type": "boolean", "description": "Include VMI inventory", "default": False},
                    "lot_controlled": {"type": "boolean", "description": "Lot controlled", "default": False},
                    "partner": {"type": "string", "description": "VMI partner", "nullable": True},
                    "protocol": {"type": "string", "description": "VMI protocol", "nullable": True},
                    "document_types": {"anyOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}], "description": "Document types as string or list", "nullable": True},
                    "test_mode": {"type": "boolean", "description": "Test mode", "default": False},
                    "connection_type": {"type": "string", "description": "Connection type", "nullable": True},
                    "reference": {"type": "string", "description": "Reference type", "nullable": True},
                    "carrier_code": {"type": "string", "description": "Carrier code", "nullable": True},
                    "check_stock_and_price": {"type": "boolean", "description": "Check stock and price flag", "default": False},
                },
            },
        ),
        types.Tool(
            name="get_labware_lims_certificate",
            description="Query LIMS Certificate from Labware.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "lot_number": {"type": "string", "description": "Lot number", "nullable": True},
                    "material_code": {"type": "string", "description": "Material code", "nullable": True},
                    "test_standards": {"anyOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}], "description": "Test standards as string or list", "nullable": True},
                    "date_range_from": {"type": "string", "description": "Date range from", "nullable": True},
                    "date_range_to": {"type": "string", "description": "Date range to", "nullable": True},
                    "include_raw_data": {"type": "integer", "description": "Include raw data", "default": 0},
                    "part_number": {"type": "string", "description": "Part number", "nullable": True},
                },
            },
        ),
        types.Tool(
            name="get_ms_dynamics_pricing",
            description="Query pricing update test data for MS Dynamics.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "product_id": {"type": "string", "description": "Product ID", "nullable": True},
                    "new_price": {"type": "number", "description": "New price", "default": 0},
                    "currency": {"type": "string", "description": "Currency (e.g., USD, EUR)", "nullable": True},
                    "discount_rate": {"type": "number", "description": "Discount rate (percentage)", "default": 0},
                    "effective_date": {"type": "string", "description": "Effective date (ISO 8601)", "nullable": True},
                    "customer_id": {"type": "string", "description": "Customer ID", "nullable": True},
                    "apply_credit_limit": {"type": "boolean", "description": "Apply credit limit", "default": False},
                    "credit_limit": {"type": "number", "description": "Credit limit", "default": 0},
                },
            },
        ),
        types.Tool(
            name="create_azure_service_bus_qms_nonconformance",
            description="Create Azure Service Bus QMS NonConformance object.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "classification": {"type": "string", "description": "Classification name", "nullable": True},
                    "source": {"type": "string", "description": "Source name", "nullable": True},
                    "reference": {"type": "string", "description": "Reference name", "nullable": True},
                    "reference_type": {"type": "string", "description": "Reference type", "nullable": True},
                    "reference_id": {"type": "string", "description": "Reference ID", "nullable": True},
                    "defect_description": {"type": "string", "description": "Defect description", "nullable": True},
                    "defect_qty": {"type": "number", "description": "Defect quantity", "default": 0},
                    "sample_size": {"type": "number", "description": "Sample size", "default": 0},
                    "spec_requirement": {"type": "string", "description": "Spec requirement", "nullable": True},
                    "actual_result": {"type": "string", "description": "Actual result", "nullable": True},
                    "detection_method": {"type": "string", "description": "Detection method", "nullable": True},
                },
            },
        ),
        types.Tool(
            name="get_azure_logic_apps_query_edi_as2_connection",
            description="Get Azure Logic Apps Query EDI/AS2 Connection.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "partner": {"type": "string", "description": "Partner name", "nullable": True},
                    "protocol": {"type": "string", "description": "Protocol name", "nullable": True},
                    "document_types": {"type": "string", "description": "Document types", "nullable": True},
                    "test_mode": {"type": "boolean", "description": "Test mode", "default": False},
                },
            },
        ),
        types.Tool(
            name="generate_powerbi_report",
            description="Generate PowerBI Report.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "report_type": {"type": "string", "description": "Report type", "nullable": True},
                    "period": {"type": "string", "description": "Period", "nullable": True},
                    "metrics": {"type": "array", "items": {"type": "string"}, "description": "Metrics", "default": []},
                    "format": {"type": "string", "description": "Format", "nullable": True},
                    "data": {"type": "string", "description": "Data", "nullable": True},
                    "partner_id": {"type": "string", "description": "Partner ID", "nullable": True},
                    "dashboard_access_url": {"type": "string", "description": "Dashboard access url", "nullable": True},
                },
            },
        ),
        types.Tool(
            name="post_schedule_teams_meeting",
            description="Schedule a Teams meeting via Microsoft Graph.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "organizer": {"type": "string", "description": "Organizer", "nullable": True},
                    "participants": {"type": "array", "items": {"type": "string"}, "description": "Participants", "default": []},
                    "start_time": {"type": "string", "description": "Start time", "nullable": True},
                    "end_time": {"type": "string", "description": "End time", "nullable": True},
                    "subject": {"type": "string", "description": "Subject", "nullable": True},
                    "body": {"type": "string", "description": "Body", "nullable": True},
                    "location": {"type": "string", "description": "Location", "nullable": True},
                    "is_online_meeting": {"type": "boolean", "description": "Is online meeting", "default": False},
                },
            },
        ),
    ]


@second_mcp_server.call_tool()
async def call_second_server_tool(name: str, arguments: dict) -> list[types.TextContent]:
    try:
        result = await second_server.call_tool(name, arguments)
        if isinstance(result, list):
            content_list = []
            for item in result:
                if hasattr(item, "text"):
                    content_list.append(types.TextContent(type="text", text=item.text))
                else:
                    text = json.dumps(item, indent=2) if not isinstance(item, str) else str(item)
                    content_list.append(types.TextContent(type="text", text=text))
            return content_list
        else:
            text = json.dumps(result, indent=2) if not isinstance(result, str) else str(result)
            return [types.TextContent(type="text", text=text)]
    except Exception as e:
        logger.error(f"Error calling second server tool {name}: {e}")
        return [types.TextContent(type="text", text=json.dumps({"error": f"Tool execution error: {str(e)}"}))]


@second_mcp_server.list_tools()
async def list_second_server_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="post_send_notification",
            description="Send a notification (e.g., email) via Exchange.",
            inputSchema={
                "type": "object",
                "required": ["recipients", "subject", "body"],
                "properties": {
                    "recipients": {"type": "array", "items": {"type": "string"}, "description": "List of recipients"},
                    "subject": {"type": "string", "description": "Subject of the notification"},
                    "body": {"type": "string", "description": "Body of the notification"},
                    "attachment": {"type": "string", "description": "Attachment of the notification", "nullable": True},
                    "type": {"type": "string", "description": "Type of notification (e.g., email)", "default": "email"},
                },
            },
        ),
        types.Tool(
            name="analyze_internal_logistics_disruption",
            description="Analyze internal logistics disruption.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "region": {"type": "string", "description": "Region name", "nullable": True},
                    "shipping_mode": {"type": "string", "description": "Shipping mode", "nullable": True},
                    "product_ids": {"type": "array", "items": {"type": "string"}, "description": "List of product IDs", "default": []},
                    "urgency_level": {"type": "string", "description": "Urgency level", "nullable": True},
                },
            },
        ),
        types.Tool(
            name="query_finance_payment",
            description="Query finance payment information.",
            inputSchema={
                "type": "object",
                "required": ["order_id"],
                "properties": {
                    "order_id": {"type": "string", "description": "Order ID"},
                    "customer_id": {"type": "string", "description": "Customer ID", "nullable": True},
                },
            },
        ),
    ]


first_server_session_task = None
first_server_session_ready = asyncio.Event()
first_session_manager = StreamableHTTPSessionManager(
    app=first_mcp_server,
    event_store=None,
    json_response=False,
    stateless=True,
)


async def first_server_run_session_manager():
    global first_server_session_task
    try:
        async with first_session_manager.run():
            logger.info("First server session manager is running")
            first_server_session_ready.set()
            while True:
                await asyncio.sleep(1)
    except asyncio.CancelledError:
        logger.info("First server session manager cancelled")
        first_server_session_ready.clear()
        raise
    except Exception as e:
        logger.error(f"First server session manager error: {e}")
        first_server_session_ready.clear()
        raise


second_server_session_task = None
second_server_session_ready = asyncio.Event()
second_session_manager = StreamableHTTPSessionManager(
    app=second_mcp_server,
    event_store=None,
    json_response=False,
    stateless=True,
)


async def second_server_run_session_manager():
    global second_server_session_task
    try:
        async with second_session_manager.run():
            logger.info("Part 2 session manager is running")
            second_server_session_ready.set()
            while True:
                await asyncio.sleep(1)
    except asyncio.CancelledError:
        logger.info("Part 2 session manager cancelled")
        second_server_session_ready.clear()
        raise
    except Exception as e:
        logger.error(f"Part 2 session manager error: {e}")
        second_server_session_ready.clear()
        raise


async def handle_streamable_http_first_server(
    scope: Scope,
    receive: Receive,
    send: Send,
    user: dict = Depends(get_current_user),
) -> None:
    await first_server_session_ready.wait()
    await first_session_manager.handle_request(scope, receive, send)


async def handle_streamable_http_second_server(
    scope: Scope,
    receive: Receive,
    send: Send,
    user: dict = Depends(get_current_user),
) -> None:
    await second_server_session_ready.wait()
    await second_session_manager.handle_request(scope, receive, send)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    global first_server_session_task, second_server_session_task

    logger.info("Starting dual server with StreamableHTTP session managers!")

    first_server_session_ready.clear()
    second_server_session_ready.clear()

    first_server_session_task = asyncio.create_task(first_server_run_session_manager())
    second_server_session_task = asyncio.create_task(second_server_run_session_manager())

    await asyncio.gather(first_server_session_ready.wait(), second_server_session_ready.wait(), return_exceptions=True)
    logger.info("Both session managers are ready!")

    try:
        yield
    finally:
        logger.info("Dual server shutting down...")
        first_server_session_ready.clear()
        second_server_session_ready.clear()

        if first_server_session_task:
            first_server_session_task.cancel()
            try:
                await first_server_session_task
            except asyncio.CancelledError:
                pass
        if second_server_session_task:
            second_server_session_task.cancel()
            try:
                await second_server_session_task
            except asyncio.CancelledError:
                pass


# Create FastAPI app
app = FastAPI(
    title="External Manufacturing MCP Dual Server",
    description="External  Manufacturing Intelligence MCP Server with dual endpoints",
    version="1.0.0",
    lifespan=lifespan,
    debug=True,
)

first_server_with_auth = JWTAuthMiddleware(handle_streamable_http_first_server)
second_server_with_auth = JWTAuthMiddleware(handle_streamable_http_second_server)

# Mount both parts at their respective endpoints
app.mount("/first_server", first_server_with_auth)
app.mount("/second_server", second_server_with_auth)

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
        "service": "External Manufacturing MCP Dual Server",
        "version": "1.0.0",
        "status": "running",
        "parts": {
            "part1": {
                "endpoint": "/first_server/",
                "description": (
                    "This endpoint simulates responses from various enterprise systems, enabling seamless testing "
                    "and development without requiring live backends. It supports matching predefined inputs with "
                    "mock outputs for a wide range of integration targets.\n\n"
                    "Mocked Systems:\n"
                    "- SAP – Handles ERP-related operations such as material, finance, or procurement workflows.\n"
                    "- Azure IoT Hub – Simulates device messaging and telemetry for IoT scenarios.\n"
                    "- TMS (Transportation Management System) – Mocks logistics and shipment-related operations.\n"
                    "- ServiceNow – Emulates ticketing and incident/request management workflows.\n"
                    "- SharePoint – Mocks interactions with document storage and collaboration features.\n"
                    "- Windchill – Simulates PLM (Product Lifecycle Management) data access.\n"
                    "- Azure Cosmos DB (QMS) – Emulates access to quality management data in Cosmos DB.\n"
                    "- Labware LIMS – Mocks retrieval of laboratory certificate data.\n"
                    "- MS Dynamics WMS – Simulates warehouse management operations in Microsoft Dynamics.\n"
                    "- MS Dynamics Pricing – Mocks pricing and quote-related endpoints from Microsoft Dynamics.\n"
                    "- Azure Service Bus (QMS) – Emulates message queue interactions related to quality management.\n"
                    "- Azure Logic Apps (EDI/AS2) – Mocks B2B integrations over EDI/AS2 protocols via Logic Apps.\n"
                    "- Power BI – Simulates interactions with embedded or published Power BI reports.\n"
                    "- Microsoft Graph (Meetings) – Emulates meeting scheduling and calendar operations via Microsoft Graph."
                ),
            },
            "part2": {
                "endpoint": "/second_server/",
                "description": (
                    "This endpoint simulates responses from additional internal systems to support testing and "
                    "integration development in isolation from production services.\n\n"
                    "Mocked Systems:\n"
                    "- Exchange – Emulates messaging or scheduling interactions with a Microsoft Exchange server.\n"
                    "- Finance Payments – Mocks financial transaction and payment processing workflows.\n"
                    "- Internal Logistics Disruption – Simulates disruption reports and workflows related to internal logistics."
                ),
            },
        },
    }


@app.get("/health")
async def health() -> dict:
    """Health check endpoint."""
    return {"status": "ok", "service": "external-manufacturing-mcp-dual-server", "version": "1.0.0"}
