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
from src.tools_part2 import (
    Get_WorkForce_Availability,
    Get_Workforce_Schedule,
    Query_Billing_System,
    Query_HR_Records,
    Query_NetworkMetrics_KPI,
    Query_SAP_Inventory,
    Query_Splunk_Logs,
    Run_ML_Forecast,
    Search_ProductCatalog_Plans,
    Search_ProductionCatalog_Plans,
    Send_Notification,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create MCP server
mcp_server = Server(name="Internal Telecom Part 2")


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available tools with comprehensive descriptions for agent usage."""
    return [
        types.Tool(
            name="Get_WorkForce_Availability",
            description="Retrieve available workforce and technicians based on geographic location, required skills, and time availability. This tool queries the workforce management system to find qualified technicians for telecommunications installations, repairs, maintenance, and emergency services. Essential for field operations scheduling, service delivery planning, and resource allocation optimization.",
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "object",
                        "description": "OPTIONAL: Geographic coordinates for technician search radius. Must contain 'lat' (latitude) and 'lon' (longitude) keys as floats. Examples: {'lat': 39.7392, 'lon': -104.9903} (Denver, CO), {'lat': 32.7767, 'lon': -96.797} (Dallas, TX), {'lat': 40.7128, 'lon': -74.0060} (NYC), {'lat': 34.0522, 'lon': -118.2437} (LA). Returns empty technicians list if location is None or missing required keys.",
                    },
                    "skills_required": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "OPTIONAL: List of required technical skills and certifications. Available skills: '5G installation', 'OTDR', 'fiber installation', 'tower climbing', 'microwave systems', 'Small Cell Certified', 'RF Engineering', 'fiber_certified', 'cable installation', 'network testing', 'equipment maintenance', 'safety certified', 'fiber optic repair', 'fusion splicing', 'emergency repair', 'level 2', 'switch replacement', 'Electrical Systems', 'PSU Replacement', 'RF Troubleshooting', 'RF Optimization', 'power_meter', 'fiber characterization', 'site survey'. Returns empty technicians list if skills_required is an empty list.",
                    },
                    "timeframe": {
                        "type": "string",
                        "description": "OPTIONAL: Time window for availability search. Values: 'this_week', 'immediate', 'next_30_days', 'ASAP', 'next 4 hours', 'current', 'next 8 hours', or ISO date ranges like '2024-06-13T08:00:00Z/2024-06-13T18:00:00Z'. Default searches general availability.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Get_Workforce_Schedule",
            description="Retrieve workforce scheduling information including employee assignments, shift details, and coverage analysis. This tool provides access to employee schedules, available time slots, work assignments, and staffing information across retail stores, field operations, and network operations centers. Essential for workforce planning, scheduling coordination, and resource allocation management.",
            inputSchema={
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "OPTIONAL: Specific employee identifier to query schedule for. Examples: 'EMP-801', 'EMP-805', 'NA-1002', 'EMP-7823', 'NOC-4521'. When provided, returns schedule for that specific employee. When omitted, returns general scheduling information.",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "OPTIONAL: Time period for schedule query. Must contain 'start' and 'end' keys in YYYY-MM-DD format. Examples: {'start': '2024-06-24', 'end': '2024-06-30'}, {'start': '2024-06-10', 'end': '2024-06-16'}, {'start': '2025-01-08', 'end': '2025-01-10'}",
                    },
                    "location": {
                        "type": "string",
                        "description": "OPTIONAL: Location filter for schedule queries. Examples: 'NOC' (Network Operations Centers), '789 Tech Park Drive' (work sites), specific facility addresses for installation sites. Used to filter schedules by work location or department.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Query_Billing_System",
            description="Query the telecommunications billing system for comprehensive customer invoice, payment, and account information. This tool provides access to billing records, payment history, account status, and financial data essential for customer service operations, account management, billing inquiries, and financial reporting.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "OPTIONAL: Customer account identifier in various supported formats. Phone number format: '556-234-8901', '667-890-1234'; Business customer format: 'C-101-A', 'CP-45'; Standard format: 'CUST-1122', 'CUST-TELECOM-89431'; International: 'EU-CUST-998'; Enterprise: 'ENT-12345'; Standard customer: 'CUST-404', 'CUST-9088', 'CUST-9901', 'CUST-102938'",
                    },
                    "query_type": {
                        "type": "string",
                        "description": "OPTIONAL: Type of billing information to retrieve. Values: 'invoice_details' (detailed invoice data), 'account_status' (account standing and status), 'billing_history' (historical billing records), 'invoice_and_payments' (combined invoice and payment data), 'invoice' (current invoice information), 'billing_status' (billing cycle status), 'retention_policy_status' (data retention compliance)",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "OPTIONAL: Time period for billing data query. Must contain 'start' and 'end' keys in YYYY-MM-DD format. Examples: {'start': '2024-01-01', 'end': '2024-12-31'}, {'start': '2024-06-01', 'end': '2024-06-30'}, {'start': '2023-10-01', 'end': '2023-12-31'}",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Query_HR_Records",
            description="Query Human Resources records to retrieve comprehensive employee information, technical skills, and certifications. This tool provides access to employee profiles, skill assessments, certification tracking, and HR data essential for workforce management, skill gap analysis, training coordination, and compliance tracking in telecommunications operations.",
            inputSchema={
                "type": "object",
                "properties": {
                    "employee_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "OPTIONAL: List of employee identifiers to query specific records. Field Technicians: 'FTQ3-001'; Network Analysts: 'NA-1002', 'NA-1016', 'NA-1024'; Engineers: 'ENG-1001', 'ENG-1012', 'ENG-1017'; General: 'E1243', 'E7321', 'E-12345'. Empty list or None returns all employees (filtered by include flags).",
                    },
                    "include_skills": {
                        "type": "boolean",
                        "description": "OPTIONAL: Include employee technical skills and competencies in response. Default: false. Skills include: '5G deployment', 'LTE Networks', 'RF Design', 'Fiber Optics Installation', 'Tower Climbing', 'Network Analysis', 'Customer Service', 'Billing Adjustment', 'Troubleshooting'.",
                    },
                    "include_certs": {
                        "type": "boolean",
                        "description": "OPTIONAL: Include employee certifications and expiry dates in response. Default: false. Certifications include: 'OSHA 10 Telecom', 'First Aid/CPR', '5G-Certified', 'Nokia Certified', 'CCNA', 'Network+ Certified', 'GDPR Awareness', 'FCC Commercial License', 'Certified Telecom Billing Specialist'.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Query_NetworkMetrics_KPI",
            description="Query network performance metrics and Key Performance Indicators (KPIs) for comprehensive service quality analysis. This tool provides real-time and historical network performance data, SLA compliance metrics, and operational KPIs essential for network monitoring, customer service quality assessment, troubleshooting, and performance reporting.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "OPTIONAL: Customer account identifier for metric analysis. Enterprise customers: 'C-101-A', 'enterprise-47526'; Standard customers: 'EC-6077', 'CUST-8819'; Gaming services: 'greentel-gaming-services'. Used to filter network performance data for specific customer connections and services.",
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "OPTIONAL: List of network performance metrics to retrieve. Available metrics: 'latency' (network delay in ms), 'packet_loss' (packet loss percentage), 'jitter' (network jitter in ms), 'uptime' (service availability percentage), 'throughput' (data throughput capacity), 'error_rate' (error rate percentage). Example: ['latency', 'packet_loss', 'jitter', 'uptime']",
                    },
                    "period": {
                        "type": "string",
                        "description": "OPTIONAL: Time period for metrics collection and analysis. Relative periods: 'last_24h', 'last_30_days', 'last_quarter', 'last_7d', '3h', 'last month'; Monthly: '2024-06', '2024-05'; Quarterly: 'Q4-2023'; ISO ranges: '2024-06-11T00:00:00Z/2024-06-12T12:00:00Z'; Date ranges: '2023-10-01/2023-10-31'; Special: 'since_activation'",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Query_SAP_Inventory",
            description="Query the SAP Enterprise Resource Planning (ERP) inventory system for telecommunications equipment and materials availability. This tool provides real-time inventory levels, stock locations, and availability information essential for network deployment planning, maintenance operations, and equipment procurement management.",
            inputSchema={
                "type": "object",
                "properties": {
                    "material_id": {
                        "type": "string",
                        "description": "OPTIONAL: Material or equipment identifier for inventory lookup. Network Hardware: 'Router-Card-XG2', 'HW-5G-8T8R', 'HW-FIBERGATEWAY-10G'; Cables: 'FiberOptic-OSP-SM-12C', 'CABLE-COAX-RG6', 'FiberOptic-Cable-96F'; Antennas: 'ANT-5G-MASSIVE-MIMO', 'ANT-SECTOR-900-1800', 'ANT-5G-T2', 'RH-5G-T2'; Test Equipment: 'OTDR-Field-Kit', 'POWER-METER-OPT'; Installation: 'Splice-Closure-96F', 'FIBER-INSTALL-KIT', 'GRK-GROUND-KIT'; Fiber Components: 'FBR-ADV-01', 'FCB-OM4-100M', 'FCB-OM4-20M'; Network Modules: 'SFP-1G-LX', 'SFP-10G-SR', 'RJ45-10G-MOD'; Equipment Upgrades: 'EQUIP-CELL-UPG2024'. Special case: Empty string (\"\") returns all available materials.",
                    },
                    "warehouse": {
                        "type": "string",
                        "description": "OPTIONAL: Warehouse location for inventory query. Major locations: 'WH-DALLAS-TX', 'WH-DENVER-CO', 'WH-SEATTLE-WA', 'DC-ATLANTA', 'FIELD-INVENTORY-MOBILE'; Regional: 'NORTHEAST-DEPOT', 'SOUTHWEST-HUB', 'PACIFIC-DISTRIBUTION'; Named facilities: 'AZ-WH-01', 'BOS-WH-01', 'CentralWarehouse-01', 'Denver Central Warehouse', 'District-7'; Descriptive: 'Central Depot - Telecom Warehouse 3B', 'Central Telecom Warehouse, Dallas, TX'. When specified, returns inventory for that specific location only.",
                    },
                    "include_reserved": {
                        "type": "boolean",
                        "description": "OPTIONAL: Include reserved inventory in availability calculations. Default: false. When true, shows both available and reserved stock levels to provide complete inventory picture for planning purposes.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Query_Splunk_Logs",
            description="Query Splunk log analytics platform for system events, performance metrics, security data, and operational intelligence. This tool provides access to comprehensive log data across telecommunications infrastructure, enabling troubleshooting, performance analysis, security auditing, and operational monitoring essential for network operations and incident response.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": 'OPTIONAL: Splunk search query using Splunk Search Processing Language (SPL). Statistical Analysis: \'index=telecom_installations team="Bravo" status IN ("success","failed") | stats count as total_installations\'; Event Search: \'source IN ("care.escalation.portal/Delta-7") event IN ("escalation_opened","escalation_resolved")\'; Security: \'user=E-9876 action=bulk_data_export\'; Network: \'interference detected source=spectrum-monitor\'',
                    },
                    "index": {
                        "type": "string",
                        "description": "OPTIONAL: Splunk index to search within for performance optimization. Available indexes: 'telecom_installations' (installation logs), 'escalation-metrics' (customer escalation events), 'security-events' (security audit logs), 'telecom-spectrum-events' (RF spectrum monitoring), 'network_ops' (network infrastructure), 'billing_systems' (billing activities). Restricts search to specific index for faster queries.",
                    },
                    "timerange": {
                        "type": "string",
                        "description": "OPTIONAL: Time range for log search to limit query scope. Relative: 'last month', 'last 7d', 'last_30_days', 'last 24h'; Specific: '-1mon@mon' (last month from beginning); Real-time: 'rt'; Custom: Use Splunk time format. Limits search timeframe for performance.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "OPTIONAL: Maximum number of results to return for performance control. Default: 100, Maximum: 1000. Prevents oversized result sets that could impact system performance.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Run_ML_Forecast",
            description="Execute machine learning forecasting models for telecommunications capacity planning, network optimization, and growth prediction. This tool provides AI-powered predictive analytics for network demand forecasting, capacity requirement planning, traffic pattern analysis, and infrastructure expansion recommendations essential for strategic network planning and resource allocation.",
            inputSchema={
                "type": "object",
                "properties": {
                    "model": {
                        "type": "string",
                        "description": "OPTIONAL: Type of machine learning forecast model to execute. Available: 'capacity_forecast' - Predicts network capacity requirements and utilization patterns, analyzes traffic growth trends, user adoption rates, and infrastructure capacity to forecast future demand and identify potential bottlenecks or expansion needs.",
                    },
                    "location": {
                        "type": "string",
                        "description": "OPTIONAL: Geographic location or network identifier for forecast analysis. ZIP codes: '80202' (Denver); Metro areas: 'Dallas', 'Seattle metro area', 'PHX-METRO'; Network sites: 'GT-6B-301', 'POP-NYC-113' (Point of Presence locations). Used to focus forecasting on specific coverage areas.",
                    },
                    "historical_months": {
                        "type": "integer",
                        "description": "OPTIONAL: Number of historical months of data to use for model training. Common values: 12 (one year), 24 (two years). Longer periods provide more stable trend analysis but may miss recent changes. Shorter periods are more responsive to recent trends but may be less statistically reliable.",
                    },
                    "forecast_months": {
                        "type": "integer",
                        "description": "OPTIONAL: Number of months to forecast into the future. Typical ranges: 3-12 months for tactical planning, 12+ months for strategic planning. Examples: 3 (quarterly planning), 6 (semi-annual planning), 12 (annual planning).",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Search_ProductCatalog_Plans",
            description="Search the telecommunications product catalog for service plans matching customer requirements and geographic availability. This tool provides access to commercial service offerings, pricing information, feature sets, and regional availability essential for sales support, customer service inquiries, plan comparisons, and service provisioning activities.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_type": {
                        "type": "string",
                        "description": "OPTIONAL: Target customer segment for plan search. Available types: 'enterprise' (large enterprise customers with complex requirements), 'business' (small to medium business customers), 'residential' (individual and household customers). Used to filter plans appropriate for specific customer segments and use cases.",
                    },
                    "features": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "OPTIONAL: List of required features and capabilities. Speed Requirements: '10G Fiber', '1 Gbps', '500 Mbps', 'bandwidth>500Mbps'; Service Level: 'high SLA', '99.99% uptime', 'Premium', 'Priority'; Technology: 'fiber', 'Fiber Connect', 'Unlimited 5G Data'; Business Features: 'static IP', 'proactive monitoring', 'managed router'; Geographic: 'Boston Metro Region', 'Miami metro coverage', 'Dallas Region'; Support: '24/7 support', 'dedicated account manager', 'business support'. Multiple features can be specified.",
                    },
                    "region": {
                        "type": "string",
                        "description": "OPTIONAL: Geographic region for plan availability filtering. Supported regions: Major Cities: 'Chicago', 'New York', 'Boston', 'Dallas', 'Miami'; Service Areas: Metropolitan regions and coverage zones; Special case: Empty string (\"\") returns plans available in all regions. Used to filter plans by regional availability and service coverage areas.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Search_ProductionCatalog_Plans",
            description="Search the production catalog for international roaming and global connectivity plans specifically designed for business users. This tool provides access to specialized international service offerings, roaming packages, and global communication plans essential for enterprise mobility, international business operations, and global workforce connectivity solutions.",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        types.Tool(
            name="Send_Notification",
            description="Send targeted notifications to customers, teams, and stakeholders using predefined messaging templates. This tool provides automated notification delivery for SLA reports, service updates, maintenance alerts, and business communications essential for customer service operations, account management, and operational coordination.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "OPTIONAL: Target recipient identifier for notification delivery. Individual Customers: 'EC-6077', 'C-101-A', 'CUST-7788', 'CUST-7789', 'EC-5678', 'EC-1138', 'EC-12345'; Business Accounts: 'teleco-networks', 'nextelecom-ops'; Internal Teams: 'FIELD_TEAMS', 'TELCONET-SECURITY'; Regional Managers: 'dfw-5g-manager' (Dallas-Fort Worth 5G Manager). Used to route notifications to appropriate recipients.",
                    },
                    "template": {
                        "type": "string",
                        "description": "OPTIONAL: Notification template type for message formatting and content. Available templates: 'sla_report' (Service Level Agreement report notification template) - Used for delivering SLA performance reports, service quality updates, maintenance notifications, and compliance reporting to customers and stakeholders. Additional templates may be available for specific business processes.",
                    },
                    "data": {
                        "type": "object",
                        "description": "OPTIONAL: Template-specific data payload for message customization. Common fields: 'report_url' (URL link to detailed reports, documentation, or resources), additional fields based on template requirements for personalized messaging.",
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
        if name == "Get_WorkForce_Availability":
            return await Get_WorkForce_Availability(**arguments)
        elif name == "Get_Workforce_Schedule":
            return await Get_Workforce_Schedule(**arguments)
        elif name == "Query_Billing_System":
            return await Query_Billing_System(**arguments)
        elif name == "Query_HR_Records":
            return await Query_HR_Records(**arguments)
        elif name == "Query_NetworkMetrics_KPI":
            return await Query_NetworkMetrics_KPI(**arguments)
        elif name == "Query_SAP_Inventory":
            return await Query_SAP_Inventory(**arguments)
        elif name == "Query_Splunk_Logs":
            return await Query_Splunk_Logs(**arguments)
        elif name == "Run_ML_Forecast":
            return await Run_ML_Forecast(**arguments)
        elif name == "Search_ProductCatalog_Plans":
            return await Search_ProductCatalog_Plans(**arguments)
        elif name == "Search_ProductionCatalog_Plans":
            return await Search_ProductionCatalog_Plans(**arguments)
        elif name == "Send_Notification":
            return await Send_Notification(**arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")
    except Exception as e:
        logger.error(f"Error calling tool {name}: {e}")
        raise


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage the lifecycle of the application."""
    logger.info("Starting Internal Telecom MCP Server Part 2")
    yield
    logger.info("Shutting down Internal Telecom MCP Server Part 2")


# Create FastAPI app
app = FastAPI(
    title="Internal Telecom MCP Server Part 2",
    description="MCP Server for Internal Telecom tools - Part 2",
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
        "message": "Internal Telecom MCP Server Part 2 is running",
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
