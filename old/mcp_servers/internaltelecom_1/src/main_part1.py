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
from src.tools_part1 import (
    Check_Logistics_Capacity,
    Check_Service_Outage_By_Location,
    Check_TMF_Compliance,
    Configure_Network_Element,
    Create_Dispatch_Ticket,
    Create_ServiceNow_Ticket,
    Enroll_LMS_Course,
    Generate_Analytics_Report,
    Get_CRM_CustomerInfo,
    Get_LMS_Progress,
    Get_NetworkOps_FiberDiagnostics,
    Get_NetworkOps_TowerStatus,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create MCP server
mcp_server = Server(name="Internal Telecom Part 1")


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available tools with comprehensive descriptions for agent usage."""
    return [
        types.Tool(
            name="Check_Logistics_Capacity",
            description="Analyze logistics capacity for delivering equipment and materials to multiple telecommunications sites. This tool checks whether all specified sites can be delivered in a single truck trip based on vehicle capacity constraints and individual site load requirements. Essential for optimizing delivery routes, scheduling field operations, and managing equipment distribution logistics.",
            inputSchema={
                "type": "object",
                "properties": {
                    "sites": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "REQUIRED: List of site names/identifiers to check delivery capacity for. Examples: ['Irving Cell Tower #0175', 'Plano Cell Site #0203', 'McKinney BTS Station #0452']",
                    },
                    "date": {
                        "type": "string",
                        "description": "REQUIRED: Delivery date in YYYY-MM-DD format for scheduling validation. Examples: '2024-06-18', '2024-07-15', '2024-12-01'",
                    },
                    "load_requirements": {
                        "type": "object",
                        "description": "REQUIRED: Dictionary mapping each site name to its load volume requirements in cubic meters (m³). If a site is not specified, default 13 m³ is assumed. Example: {'Irving Cell Tower #0175': 13.0, 'Plano Cell Site #0203': 13.0, 'McKinney BTS Station #0452': 15.0}",
                    },
                },
                "required": ["sites", "date", "load_requirements"],
            },
        ),
        types.Tool(
            name="Check_Service_Outage_By_Location",
            description="Check for service outages and network disruptions at specific geographic locations. This tool queries the network operations center for real-time outage information affecting telecommunications services at customer sites or infrastructure locations. Critical for customer support, incident response, and service quality management.",
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "object",
                        "description": "REQUIRED: Location information for outage lookup. Must contain at least one key: 'address' (full street address including city/state, e.g., 'Aurora, CO', '456 Maple Avenue, Downtown') or 'zip_code' (5-digit ZIP code, e.g., '78701', '80302', '33101', '94105', '90210', '11214')",
                    },
                    "service_type": {
                        "type": "string",
                        "description": "OPTIONAL: Type of telecommunications service to check for outages. Options: 'fiber'/'fiber_internet'/'Fiber'/'Fiber Installation' (fiber optic services), '5G'/'mobile_data'/'wireless' (cellular/mobile services), 'power' (power infrastructure), 'broadband' (general broadband), 'all' (check all service types, default)",
                    },
                },
                "required": ["location"],
            },
        ),
        types.Tool(
            name="Check_TMF_Compliance",
            description="Verify compliance with TeleManagement Forum (TMF) standards and other telecommunications industry regulations. This tool performs detailed compliance assessments against specific standards and returns actionable gap analysis reports. Essential for regulatory compliance, industry certification, and standards adherence verification.",
            inputSchema={
                "type": "object",
                "properties": {
                    "standard": {
                        "type": "string",
                        "description": "REQUIRED: The telecommunications standard or regulation to check compliance against. Available standards: 'TMF621' (Service Catalog Management API), 'TMF633'/'TMF 633' (Service Catalog Management), 'TMF' (General TMF standards), 'ISO 9001:2015' (Quality Management Systems), 'FCC Part 1, Section 1.1307(b) & FCC Section 2.948' (FCC RF exposure and equipment regulations)",
                    },
                    "scope": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "OPTIONAL: Specific areas or components to include in compliance check. Options: 'service_catalog' (service catalog implementation), 'apis' (API specification and implementation), 'processes' (business process compliance), 'all' (all applicable areas for the specified standard, default)",
                    },
                },
                "required": ["standard"],
            },
        ),
        types.Tool(
            name="Configure_Network_Element",
            description="Configure telecommunications network equipment and infrastructure elements. This tool applies configuration changes, updates settings, verifies configurations, and manages network device operations for routers, switches, base stations, and other telecom equipment. Critical for network management, device provisioning, and infrastructure maintenance.",
            inputSchema={
                "type": "object",
                "properties": {
                    "device_id": {
                        "type": "string",
                        "description": "REQUIRED: Unique identifier for the target network device. Examples: 'edge-router-SFO-03', 'CORE-ATL-03', 'CR-01', 'RTR-MIA-C1', 'GT-2B-105', 'DAL-C-012', '5G-CHI-12', 'RTR-PHL-CORE-02'",
                    },
                    "config_operation": {
                        "type": "string",
                        "description": "REQUIRED: Type of configuration operation to perform. Options: 'ACL_block_IP' (Apply Access Control List), 'apply_profile' (Apply predefined profile), 'apply' (Apply general configuration), 'show' (Display configuration/status), 'update_channel' (Update radio frequency), 'verify_config' (Verify configuration), 'push' (Push new configuration), 'apply_policy' (Apply QoS/security/routing policies)",
                    },
                    "config_payload": {
                        "type": "object",
                        "description": "OPTIONAL: Configuration parameters to apply. Structure varies by element type and operation.",
                    },
                },
                "required": ["device_id", "config_operation"],
            },
        ),
        types.Tool(
            name="Create_Dispatch_Ticket",
            description="Create field service dispatch tickets for scheduling on-site telecommunications work. This tool generates work orders for technicians to perform installations, repairs, maintenance, and service calls at customer or infrastructure locations. Essential for field operations management, technician scheduling, and service delivery coordination.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "REQUIRED: Unique customer identifier for the service request. Examples: 'C-9982', 'CUST-001', 'C-12345'",
                    },
                    "date": {
                        "type": "string",
                        "description": "REQUIRED: Scheduled date for the field service dispatch. Format: 'YYYY-MM-DD'. Examples: '2024-06-15', '2024-12-01', '2025-01-10'",
                    },
                    "technician": {
                        "type": "string",
                        "description": "OPTIONAL: Name or identifier of the technician to assign to this dispatch. Examples: 'John Smith', 'Tech-001', 'Sarah Johnson'. If not specified, the system will auto-assign based on availability and location",
                    },
                    "location": {
                        "type": "string",
                        "description": "OPTIONAL: Service location address where work will be performed. Examples: '123 Main Street, Austin, TX', 'Cell Tower Site #175', 'Customer Premises'",
                    },
                },
                "required": ["customer_id", "date"],
            },
        ),
        types.Tool(
            name="Create_ServiceNow_Ticket",
            description="Create ServiceNow tickets for IT service management, incident tracking, and workflow automation. This tool integrates with the ServiceNow platform to generate tickets for various IT operations, network issues, service requests, and change management processes. Essential for ITSM workflows, incident management, and operational tracking.",
            inputSchema={
                "type": "object",
                "properties": {
                    "priority": {
                        "type": "string",
                        "description": "REQUIRED: Priority level. Valid values: 'P1' (Critical/Emergency), 'P2' (High priority), 'P3' (Medium priority), 'P4' (Low priority). Alternative format: '1-Critical', '2-High', '3-Medium', '4-Low'",
                    },
                    "description": {
                        "type": "string",
                        "description": "OPTIONAL: Detailed description. Examples: 'Water ingress detected on RRU at GT-2B-105', 'BGP dampening configuration automatically applied', 'High jitter and QoS buffer overflow events detected'",
                    },
                    "assignment_group": {
                        "type": "string",
                        "description": "REQUIRED: Team responsible for handling the ticket. Options include: 'Network Operations', 'Core Network Operations', 'Field Operations - Fiber Repairs', 'Architecture', 'Network Security', 'Capacity Planning Team', 'RF Interference Response', 'Account Management', 'Fiber Provisioning', 'InfoSec', 'Logistics', '5G Rollout Tracking', 'Emergency Parts Fulfillment Team', 'Security Operations', 'Billing Provisioning Team', 'LMS Admin Team', 'Major Incident Management', 'Telecom NOC Operations'",
                    },
                    "affected_ci": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "OPTIONAL: List of affected Configuration Items (CIs) or network elements. Examples: ['BR-ATL-02'], ['F-ATL-303'], ['RTR-MIA-C1'], ['GT-2B-105']",
                    },
                    "category": {
                        "type": "string",
                        "description": "OPTIONAL: Ticket category for classification. Options: 'incident' (incident management), 'service_request' (service requests), 'change_request' (change management), 'problem' (problem management), 'Network Issue' (network problems), 'Equipment Failure' (hardware failures), 'Churn Prevention' (customer retention)",
                    },
                },
                "required": ["priority", "assignment_group"],
            },
        ),
        types.Tool(
            name="Enroll_LMS_Course",
            description="Enroll employees in Learning Management System (LMS) courses for training and certification. This tool manages employee enrollment in mandatory training, professional development courses, safety certification programs, and technical skill development within the corporate LMS platform. Essential for workforce development, compliance training, and skill management.",
            inputSchema={
                "type": "object",
                "properties": {
                    "employee_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "REQUIRED: List of employee identifiers to enroll in the specified course. Examples: ['FTQ3-001', 'FTQ3-002', 'EMP-001'], ['E-12345', 'E-67890']. Can handle bulk enrollments with multiple employee IDs in a single operation",
                    },
                    "course_id": {
                        "type": "string",
                        "description": "REQUIRED: Course identifier. Examples: 'Safety Protocols 101', 'TELCO-FND-2024-01' (Telecommunications Fundamentals), '5G-TECH-ADV', 'FIBER-CERT', 'NET-SEC-101'",
                    },
                },
                "required": ["employee_ids", "course_id"],
            },
        ),
        types.Tool(
            name="Generate_Analytics_Report",
            description="Generate comprehensive analytics reports for business intelligence, compliance, performance monitoring, and operational insights. This tool creates data-driven reports across various telecommunications business functions including training, network operations, compliance, and customer analytics. Essential for decision-making, performance tracking, and regulatory reporting.",
            inputSchema={
                "type": "object",
                "properties": {
                    "report_type": {
                        "type": "string",
                        "description": "REQUIRED: Type of analytics report to generate. Options: 'training_summary'/'training_progress' (training metrics), 'team_productivity_summary' (team performance), 'coverage_gap' (staffing analysis), 'PCI-DSS Quarterly Compliance' (PCI compliance), 'gap_analysis' (TMF compliance gaps), 'cohort_capacity_summary' (training capacity), 'TMF API Compliance & Gateway Errors' (API compliance), 'PMP Compliance' (certification compliance), 'CRM_Access_Audit' (CRM audit), 'security_incident' (security analysis), 'readiness' (operational readiness), 'reorder' (inventory reports), 'skills_gap_analysis' (skills assessment)",
                    },
                    "data": {
                        "type": "object",
                        "description": "OPTIONAL: Report-specific filters. Common fields: cohort_id ('5G-DFW-Q1', '5G-Q2-2024'), team ('Network Operations', 'Network Engineering', 'Bravo'), location ('Atlanta Metro Area'), region ('Central US'), role ('Level 3 Fiber Technician'), warehouse ('CentralWarehouse-01'), assignment_group ('5G Rollout Tracking'), employee_id, department, compliance_score (float), log_summary (dict with metrics)",
                    },
                    "format": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "OPTIONAL: Report output format. Valid values: ['pdf'] (Portable Document Format), ['excel'] (Microsoft Excel .xlsx), ['csv'] (comma-separated values), ['json'] (JSON format), ['dashboard'] (interactive web dashboard). Default: ['pdf']",
                    },
                },
                "required": ["report_type"],
            },
        ),
        types.Tool(
            name="Get_CRM_CustomerInfo",
            description="Retrieve comprehensive customer information from the Customer Relationship Management (CRM) system. This tool provides access to customer profiles, account details, service subscriptions, and billing information for telecommunications service management and customer support operations. Essential for customer service, account management, and billing inquiries.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "REQUIRED: Customer identifier in various supported formats. Phone numbers: '441-789-2341', '667-890-1234'. Business IDs: 'C-451', 'CUST-1122', 'EC-1138', 'CUST-4321'. Legacy IDs: 'CUST-7789', 'CUST-404', 'CUST-9088'. Note: Some IDs may return null if customer not found.",
                    },
                    "include_services": {
                        "type": "boolean",
                        "description": "OPTIONAL: Whether to include detailed service subscription information. Default: true",
                    },
                    "include_billing": {
                        "type": "boolean",
                        "description": "OPTIONAL: Whether to include current billing and balance information. Default: false",
                    },
                },
                "required": ["customer_id"],
            },
        ),
        types.Tool(
            name="Get_LMS_Progress",
            description="Retrieve Learning Management System (LMS) training progress and completion metrics for employee cohorts. This tool provides detailed progress tracking for corporate training programs, certification courses, and professional development initiatives across different employee groups and skill areas. Essential for training management, compliance tracking, and workforce development monitoring.",
            inputSchema={
                "type": "object",
                "properties": {
                    "cohort_id": {
                        "type": "string",
                        "description": "REQUIRED: Training cohort identifier. Available cohorts: 'NOC-Team-B' (Network Operations Center Team B), 'Delta-5' (Delta training cohort 5), '5G-DFW-Q1' (5G Dallas-Fort Worth Q1), '5G-C2023' (5G Certification 2023), 'NOV-2024' (November 2024), 'FO-2024' (Fiber Optics 2024), '5G-DFW-Q2' (5G Dallas-Fort Worth Q2)",
                    },
                    "course_id": {
                        "type": "string",
                        "description": "REQUIRED: Course identifier. Available courses: 'Advanced Troubleshooting', '5G_CERT_TRAINING', 'ARC-301'/'ARC-401' (Architecture courses), 'SEC-101' (Security fundamentals), '5G-Engineer-Cert', 'Fiber Optics Fundamentals', 'Advanced Diagnostics 201'",
                    },
                    "include_scores": {
                        "type": "boolean",
                        "description": "OPTIONAL: Whether to include average score and performance metrics. Default: true",
                    },
                },
                "required": ["cohort_id", "course_id"],
            },
        ),
        types.Tool(
            name="Get_NetworkOps_FiberDiagnostics",
            description="Perform comprehensive fiber optic cable diagnostic tests using OTDR (Optical Time Domain Reflectometer) technology. This tool analyzes fiber cable integrity, measures signal loss, identifies reflection points, and detects physical faults in the telecommunications fiber infrastructure. Critical for network maintenance, fault detection, and fiber infrastructure monitoring.",
            inputSchema={
                "type": "object",
                "properties": {
                    "segment_id": {
                        "type": "string",
                        "description": "REQUIRED: Unique identifier for the fiber optic cable segment to test. Examples: 'F-ATL-303' (Atlanta), 'F-US-DAL-1138' (Dallas), 'FTH-2341-A to B' (Fiber-to-home), 'FS-901-B', 'F-UK-MAN-808' (Manchester UK), 'FS-998', 'F-EU-AMS-401' (Amsterdam), 'FS-4401'",
                    },
                    "test_type": {
                        "type": ["string", "array"],
                        "description": "OPTIONAL: Type of diagnostic test. Options: 'OTDR' (Optical Time Domain Reflectometer), 'power' (power measurement), 'loss' (loss measurement), 'reflectance' (reflectance test), 'full' (comprehensive test). Can be string or array format. Default: 'OTDR'",
                    },
                },
                "required": ["segment_id"],
            },
        ),
        types.Tool(
            name="Get_NetworkOps_TowerStatus",
            description="Retrieve operational status, performance metrics, and health information for cellular towers and base stations. This tool monitors network infrastructure performance, capacity utilization, and service quality across the telecommunications tower network. Essential for network operations, performance monitoring, and infrastructure management.",
            inputSchema={
                "type": "object",
                "properties": {
                    "tower_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "REQUIRED: List of cellular tower identifiers to query. Examples: ['GT-3C-104'] (Georgia Tower), ['DAL-C-007'] (Dallas Cell), ['CE-404','CE-405'] (Cell Equipment), ['GT-7B-N-101','GT-7B-N-107'] (Georgia Tower 7B North), ['DTN-5G-111'] (Downtown 5G), ['GT-2B-105'], ['SYD-04'] (Sydney), ['DTN-ULTRA-0567'] (5G Ultra tower)",
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "OPTIONAL: List of performance metrics to retrieve. Options: 'packet_loss' (percentage 0.0-100.0%), 'latency' (milliseconds), 'throughput' (Mbps). Default: basic status only",
                    },
                    "timerange": {
                        "type": "string",
                        "description": "OPTIONAL: Time range for metrics. Formats: ISO 8601 range ('2024-06-01T16:00:00Z/2024-06-01T22:00:00Z') or duration ('PT1H', 'PT24H'). Default: real-time",
                    },
                },
                "required": ["tower_ids"],
            },
        ),
    ]


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> Any:
    """Route tool calls to the appropriate function."""
    try:
        if name == "Check_Logistics_Capacity":
            return await Check_Logistics_Capacity(**arguments)
        elif name == "Check_Service_Outage_By_Location":
            return await Check_Service_Outage_By_Location(**arguments)
        elif name == "Check_TMF_Compliance":
            return await Check_TMF_Compliance(**arguments)
        elif name == "Configure_Network_Element":
            return await Configure_Network_Element(**arguments)
        elif name == "Create_Dispatch_Ticket":
            return await Create_Dispatch_Ticket(**arguments)
        elif name == "Create_ServiceNow_Ticket":
            return await Create_ServiceNow_Ticket(**arguments)
        elif name == "Enroll_LMS_Course":
            return await Enroll_LMS_Course(**arguments)
        elif name == "Generate_Analytics_Report":
            return await Generate_Analytics_Report(**arguments)
        elif name == "Get_CRM_CustomerInfo":
            return await Get_CRM_CustomerInfo(**arguments)
        elif name == "Get_LMS_Progress":
            return await Get_LMS_Progress(**arguments)
        elif name == "Get_NetworkOps_FiberDiagnostics":
            return await Get_NetworkOps_FiberDiagnostics(**arguments)
        elif name == "Get_NetworkOps_TowerStatus":
            return await Get_NetworkOps_TowerStatus(**arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")
    except Exception as e:
        logger.error(f"Error calling tool {name}: {e}")
        raise


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage the lifecycle of the application."""
    logger.info("Starting Internal Telecom MCP Server Part 1")
    yield
    logger.info("Shutting down Internal Telecom MCP Server Part 1")


# Create FastAPI app
app = FastAPI(
    title="Internal Telecom MCP Server Part 1",
    description="MCP Server for Internal Telecom tools - Part 1",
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
        "message": "Internal Telecom MCP Server Part 1 is running",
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
