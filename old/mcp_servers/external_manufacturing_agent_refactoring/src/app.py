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
from src.tools import (
    analyze_logistics_disruption_response_provider,
    check_qms_compliance_response_provider,
    check_wms_inventory_response_provider,
    configure_edi_as2_response_provider,
    create_qms_non_conformance_response_provider,
    generate_powerbi_report_response_provider,
    get_sap_order_status_response_provider,
    get_tms_shipment_tracking_response_provider,
    process_servicenow_rma_response_provider,
    query_finance_payment_response_provider,
    query_lims_certificate_response_provider,
    query_mes_production_progress_response_provider,
    query_plm_specifications_response_provider,
    schedule_teams_meeting_response_provider,
    search_sharepoint_productcatalog_response_provider,
    send_exchange_notification_response_provider,
    update_dynamics_pricing_response_provider,
)
from src.utils import TestCaseLoader, TestCaseResponseProvider

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

response_provider_map = {
    "Analyze_Logistics_Disruption": analyze_logistics_disruption_response_provider,
    "Check_QMS_Compliance": check_qms_compliance_response_provider,
    "Check_WMS_Inventory": check_wms_inventory_response_provider,
    "Configure_EDI_AS2": configure_edi_as2_response_provider,
    "Create_QMS_NonConformance": create_qms_non_conformance_response_provider,
    "Generate_PowerBI_Report": generate_powerbi_report_response_provider,
    "Get_SAP_OrderStatus": get_sap_order_status_response_provider,
    "Get_TMS_ShipmentTracking": get_tms_shipment_tracking_response_provider,
    "Process_ServiceNow_RMA": process_servicenow_rma_response_provider,
    "Query_Finance_Payment": query_finance_payment_response_provider,
    "Query_LIMS_Certificate": query_lims_certificate_response_provider,
    "Query_MES_ProductionProgress": query_mes_production_progress_response_provider,
    "Query_PLM_Specifications": query_plm_specifications_response_provider,
    "Schedule_Teams_Meeting": schedule_teams_meeting_response_provider,
    "Search_SharePoint_ProductCatalog": search_sharepoint_productcatalog_response_provider,
    "Send_Exchange_Notification": send_exchange_notification_response_provider,
    "Update_Dynamics_Pricing": update_dynamics_pricing_response_provider,
}

test_cases_dir = os.path.join(os.path.dirname(__file__), "..", "test_cases")
test_case_loader = TestCaseLoader(test_cases_dir)
test_case_provider = TestCaseResponseProvider(test_case_loader, response_provider_map)

mcp_server = Server(name="external-manufacturing-server")


def get_all_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="Analyze_Logistics_Disruption",
            description=(
                "Analyzes and forecasts logistics disruptions and delays in the supply chain for a given region, set of products, urgency level, and shipping mode. "
                "Returns the reason for delay, average delay duration, mitigation plan, and whether the situation is considered force majeure.\n\n"
                "Parameters:\n"
                "- region (string, required): Geographic region for which the logistics disruption analysis is requested (e.g., 'US_Midwest', 'Asia').\n"
                "- product_ids (array of string, optional): List of product identifiers to analyze (e.g., ['SKU-14522']).\n"
                "- urgency_level (string, optional): Urgency level of the shipment (e.g., 'standard', 'high', 'urgent', 'priority').\n"
                "- shipping_mode (string, optional): Shipping mode (e.g., 'ocean', 'ocean_freight', 'Sea Freight').\n\n"
                "Returns:\n"
                "- delay_reason (string): The reason for the delay (e.g., 'port congestion', 'carrier strike').\n"
                "- avg_delay_days (number): Average number of days of delay.\n"
                "- mitigation_plan (string): Plan to mitigate the delay.\n"
                "- force_majeure (boolean): Whether the disruption is considered force majeure."
            ),
            inputSchema={
                "type": "object",
                "required": ["region"],
                "properties": {
                    "region": {"type": "string", "description": "Geographic region for which the logistics disruption analysis is requested."},
                    "product_ids": {"type": "array", "items": {"type": "string"}, "description": "List of product identifiers to analyze."},
                    "urgency_level": {"type": "string", "description": "Urgency level of the shipment."},
                    "shipping_mode": {"type": "string", "description": "Shipping mode."},
                },
            },
        ),
        types.Tool(
            name="Check_QMS_Compliance",
            description=(
                "Checks whether a part, batch, or facility meets specified Quality Management System (QMS) standards and compliance requirements. "
                "Returns compliance status, certificates, and optionally RMA or batch information if applicable.\n\n"
                "Parameters:\n"
                "- standard (array of string, required): List of QMS or regulatory standards to check compliance against (e.g., ['ISO 9001:2015', 'REACH']).\n"
                "- scope (string, required): The operational or product scope for which compliance is being checked (e.g., 'Design and manufacture of stainless steel flanges').\n"
                "- part (array of string, optional): List of part numbers, batches, or product identifiers to check (e.g., ['SS-4598A']).\n"
                "- compile_audit_package (boolean, optional): Whether to compile a full audit package for the compliance request.\n"
                "- data_period_months (number, optional): Number of months of data to include in the audit package.\n\n"
                "Returns:\n"
                "- compliance_status (boolean): Whether the part, batch, or facility is compliant with the requested standards.\n"
                "- certificates (array): List of compliance certificates and their details.\n"
                "- rma_id (string): RMA identifier if an RMA is created as part of the compliance process.\n"
                "- batch_id (string): Batch identifier if relevant.\n"
                "- status (string): Status of the compliance check or RMA process.\n"
                "- requested_by (string): Who requested the compliance check.\n"
                "- approval_status (string): Approval status for the compliance or RMA.\n"
                "- creation_timestamp (string): Timestamp of compliance check or RMA creation.\n"
                "- documents (array): List of related documents or forms."
            ),
            inputSchema={
                "type": "object",
                "required": ["standard", "scope"],
                "properties": {
                    "standard": {"type": "array", "items": {"type": "string"}, "description": "List of QMS or regulatory standards to check compliance against."},
                    "scope": {"type": "string", "description": "The operational or product scope for which compliance is being checked."},
                    "part": {"type": "array", "items": {"type": "string"}, "description": "List of part numbers, batches, or product identifiers to check."},
                    "compile_audit_package": {"type": "boolean", "description": "Whether to compile a full audit package for the compliance request."},
                    "data_period_months": {"type": "number", "description": "Number of months of data to include in the audit package."},
                },
            },
        ),
        types.Tool(
            name="Check_WMS_Inventory",
            description=(
                "Checks the inventory status of one or more SKUs in a specified warehouse or across all warehouses. "
                "Returns detailed inventory information, including available, reserved, and quarantined quantities, incoming shipments, and storage locations. "
                "Can also include VMI (Vendor Managed Inventory) and lot control information, and optionally check stock and price.\n\n"
                "Parameters:\n"
                "- sku (array of string, required): List of SKU identifiers to check inventory for (e.g., ['SKU-1234', 'SKU-5678']).\n"
                "- warehouse (string, required): Warehouse to check inventory in (e.g., 'ALL', 'DC-East').\n"
                "- include_incoming (boolean, required): Whether to include incoming shipments in the inventory results.\n"
                "- include_vmi (boolean, required): Whether to include Vendor Managed Inventory in the results.\n"
                "- lot_controlled (boolean, required): Whether to include lot-controlled inventory information.\n"
                "- check_stock_and_price (boolean, optional): Whether to check both stock and price for the SKUs.\n\n"
                "Returns:\n"
                "- inventory (array): List of inventory records for each SKU, "
                "including available, reserved, and quarantined quantities, "
                "incoming shipments, locations, reorder points, safety stock, and ABC class."
            ),
            inputSchema={
                "type": "object",
                "required": ["sku", "warehouse", "include_incoming", "include_vmi", "lot_controlled"],
                "properties": {
                    "sku": {"type": "array", "items": {"type": "string"}, "description": "List of SKU identifiers to check inventory for."},
                    "warehouse": {"type": "string", "description": "Warehouse to check inventory in."},
                    "include_incoming": {"type": "boolean", "description": "Whether to include incoming shipments in the inventory results."},
                    "include_vmi": {"type": "boolean", "description": "Whether to include Vendor Managed Inventory in the results."},
                    "lot_controlled": {"type": "boolean", "description": "Whether to include lot-controlled inventory information."},
                    "check_stock_and_price": {"type": "boolean", "description": "Whether to check both stock and price for the SKUs."},
                },
            },
        ),
        types.Tool(
            name="Configure_EDI_AS2",
            description=(
                "Configures an EDI (Electronic Data Interchange) AS2 connection with a specified partner for exchanging business documents. "
                "Returns connection status, certificate details, test results, and go-live date for the AS2 integration.\n\n"
                "Parameters:\n"
                "- partner (string, required): The name of the business partner or organization for the AS2 connection (e.g., 'distributor', 'RetailCo').\n"
                "- protocol (string, required): The EDI protocol to use (should be 'AS2').\n"
                "- document_types (array of string, required): List of EDI document types to be exchanged (e.g., ['850_PO', '810_Invoice']).\n"
                "- test_mode (boolean, required): Whether to configure the connection in test mode or production mode.\n\n"
                "Returns:\n"
                "- connection_id (string): Unique identifier for the AS2 connection.\n"
                "- status (string): Status of the connection (e.g., 'configured', 'active', 'testing').\n"
                "- certificates (object): Certificate details for the AS2 connection.\n"
                "- test_results (object): Results of connection and document exchange tests.\n"
                "- go_live_date (string): Date when the AS2 connection is scheduled to go live."
            ),
            inputSchema={
                "type": "object",
                "required": ["partner", "protocol", "document_types", "test_mode"],
                "properties": {
                    "partner": {"type": "string", "description": "The name of the business partner or organization for the AS2 connection."},
                    "protocol": {"type": "string", "description": "The EDI protocol to use (should be 'AS2')."},
                    "document_types": {"type": "array", "items": {"type": "string"}, "description": "List of EDI document types to be exchanged."},
                    "test_mode": {"type": "boolean", "description": "Whether to configure the connection in test mode or production mode."},
                },
            },
        ),
        types.Tool(
            name="Create_QMS_NonConformance",
            description=(
                "Creates a new Quality Management System (QMS) Non-Conformance Report (NCR) for a detected defect or process deviation. "
                "Returns the NCR number, status, assigned personnel, containment actions, and other details for tracking and resolution.\n\n"
                "Parameters:\n"
                "- classification (string, required): Severity or type of non-conformance (e.g., 'major', 'critical').\n"
                "- source (string, required): Source of the non-conformance (e.g., 'incoming', 'customer', 'in-process', 'audit').\n"
                "- reference (object, required): Reference to the related batch, shipment, order, or audit. Includes:\n"
                "    - type (string): Type of reference (e.g., 'batch', 'shipment', 'po', 'audit').\n"
                "    - id (string): Identifier for the reference (e.g., 'B56923', 'SH-445623').\n"
                "- defect_description (string, required): Description of the defect or non-conformance.\n"
                "- spec_requirement (string, optional): Specification or requirement that was not met.\n"
                "- actual_result (string, optional): Actual result or measurement observed.\n"
                "- detection_method (string, required): Method used to detect the non-conformance (e.g., 'visual', 'dimensional', 'functional').\n"
                "- defect_qty (number, optional): Quantity of defective items found.\n"
                "- sample_size (number, optional): Size of the sample inspected.\n\n"
                "Returns:\n"
                "- ncr_number (string): Unique identifier for the non-conformance report.\n"
                "- created_date (string): Date and time the NCR was created.\n"
                "- status (string): Current status of the NCR (e.g., 'containment', 'open').\n"
                "- assigned_to (object): Person assigned to resolve the NCR, including name, department, and email.\n"
                "- response_due (string): Due date for the initial response or containment action.\n"
                "- containment_actions (array): List of actions taken to contain the non-conformance.\n"
                "- d8_required (boolean): Whether an 8D (Eight Disciplines) corrective action process is required.\n"
                "- cost_impact (number): Estimated or actual cost impact of the non-conformance."
            ),
            inputSchema={
                "type": "object",
                "required": ["classification", "source", "reference", "defect_description", "detection_method"],
                "properties": {
                    "classification": {"type": "string", "description": "Severity or type of non-conformance."},
                    "source": {"type": "string", "description": "Source of the non-conformance."},
                    "reference": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string", "description": "Type of reference (e.g., 'batch', 'shipment', 'po', 'audit')."},
                            "id": {"type": "string", "description": "Identifier for the reference."},
                        },
                        "required": ["type", "id"],
                        "description": "Reference to the related batch, shipment, order, or audit.",
                    },
                    "defect_description": {"type": "string", "description": "Description of the defect or non-conformance."},
                    "spec_requirement": {"type": "string", "description": "Specification or requirement that was not met."},
                    "actual_result": {"type": "string", "description": "Actual result or measurement observed."},
                    "detection_method": {"type": "string", "description": "Method used to detect the non-conformance."},
                    "defect_qty": {"type": "number", "description": "Quantity of defective items found."},
                    "sample_size": {"type": "number", "description": "Size of the sample inspected."},
                },
            },
        ),
        types.Tool(
            name="Generate_PowerBI_Report",
            description=(
                "Generates a PowerBI report based on the specified report type, period, metrics, format, and data context. "
                "Returns a report ID, download URL, file size, expiration, and insights extracted from the report.\n\n"
                "Parameters:\n"
                "- report_type (string, required): The type of report to generate (e.g., 'financial_summary', 'QBR_deck_data_summary').\n"
                "- period (string, required): The reporting period (e.g., 'Q4-2023', '2024-06').\n"
                "- metrics (array of string, required): List of metrics or KPIs to include in the report (e.g., ['revenue_YoY_growth', 'OTIF']).\n"
                "- format (string, required): The output format for the report (e.g., 'excel', 'pdf', 'PowerBI').\n"
                "- data (object, required): Additional context or filters for the report, such as account ID, order ID, or other relevant parameters.\n\n"
                "Returns:\n"
                "- report_id (string): Unique identifier for the generated report.\n"
                "- url (string): Download or access URL for the report.\n"
                "- file_size (string): Size of the generated report file.\n"
                "- expiration (string): Expiration date/time for the report link.\n"
                "- insights (object): Key insights, summaries, or extracted data from the report."
            ),
            inputSchema={
                "type": "object",
                "required": ["report_type", "period", "metrics", "format", "data"],
                "properties": {
                    "report_type": {"type": "string", "description": "The type of report to generate."},
                    "period": {"type": "string", "description": "The reporting period."},
                    "metrics": {"type": "array", "items": {"type": "string"}, "description": "List of metrics or KPIs to include in the report."},
                    "format": {"type": "string", "description": "The output format for the report."},
                    "data": {"type": "object", "description": "Additional context or filters for the report."},
                },
            },
        ),
        types.Tool(
            name="Get_SAP_OrderStatus",
            description=(
                "Retrieves the current status and details of an order from the SAP system, including production, shipping, and hold information. "
                "Returns order status, creation date, item details, and any holds or additional financial/shipping information.\n\n"
                "Parameters:\n"
                "- order_id (string, required): The unique identifier of the order to retrieve status for (e.g., 'PO-2024-78432').\n"
                "- include_history (boolean, required): Whether to include the order's status history in the response.\n"
                "- include_holds (boolean, required): Whether to include information about any holds on the order (e.g., credit, material, or quality holds).\n\n"
                "Returns:\n"
                "- order_id (string): The order identifier.\n"
                "- status (string): The current status of the order (e.g., 'in_production', 'confirmed', 'shipped', 'delivered').\n"
                "- creation_date (string): The date the order was created.\n"
                "- items (array): List of items in the order, including SKU, quantity, unit price, and unit of measure.\n"
                "- holds (array): List of any holds on the order, including type, reason, and resolution ETA.\n"
                "- Additional fields may include account, payment, invoice, shipment, or performance summary details depending on the order."
            ),
            inputSchema={
                "type": "object",
                "required": ["order_id", "include_history", "include_holds"],
                "properties": {
                    "order_id": {"type": "string", "description": "The unique identifier of the order to retrieve status for."},
                    "include_history": {"type": "boolean", "description": "Whether to include the order's status history in the response."},
                    "include_holds": {"type": "boolean", "description": "Whether to include information about any holds on the order."},
                },
            },
        ),
        types.Tool(
            name="Get_TMS_ShipmentTracking",
            description=(
                "Retrieves real-time shipment tracking information from the Transportation Management System (TMS) "
                "for a given reference (order, tracking number, or container), "
                "optionally filtered by carrier and including proof of delivery (POD) or customs clearance details. "
                "Returns tracking number, carrier details, "
                "shipment status, current location, estimated and actual delivery times, service level, "
                "shipment dimensions, event history, and optional POD and customs information.\n\n"
                "Parameters:\n"
                "- reference (object, required): Reference to the shipment.\n"
                "    - type (string, required): The type of reference (e.g., 'order', 'tracking', 'container').\n"
                "    - value (string, required): The value of the reference (e.g., order number, tracking number, or container ID; may be a comma-separated list for multiple containers).\n"
                "- carrier_code (string, optional): The SCAC or code of the carrier to filter the tracking information (e.g., 'FDXE', 'UPSX').\n"
                "- include_pod (boolean, optional): Whether to include proof of delivery (POD) details in the response.\n"
                "- include_customs (boolean, optional): Whether to include customs clearance information in the response.\n\n"
                "Returns:\n"
                "- tracking_number (string): The shipment's tracking number.\n"
                "- carrier (object): Carrier details, including name, SCAC, and mode.\n"
                "- status (string): Current shipment status (e.g., 'in_transit', 'delivered', 'picked_up', 'exception').\n"
                "- current_location (object): Facility, city, country, and coordinates of the shipment.\n"
                "- eta (string): Estimated time of arrival.\n"
                "- actual_delivery (string): Actual delivery timestamp, if delivered.\n"
                "- service_level (string): Service level (e.g., 'Ground', 'Next Day', 'Standard Ocean').\n"
                "- dimensions (object): Weight, pieces, and pallets.\n"
                "- events (array): List of shipment events with timestamps, locations, and status updates.\n"
                "- pod (object): Proof of delivery details, if requested.\n"
                "- customs (object): Customs clearance status and date, if requested.\n"
                "- Additional fields may be present depending on the shipment and carrier."
            ),
            inputSchema={
                "type": "object",
                "required": ["reference"],
                "properties": {
                    "reference": {
                        "type": "object",
                        "required": ["type", "value"],
                        "properties": {
                            "type": {"type": "string", "description": "The type of reference (e.g., 'order', 'tracking', 'container')."},
                            "value": {"type": "string", "description": "The value of the reference (order number, tracking number, or container ID; may be comma-separated for multiple containers)."},
                        },
                        "description": "Reference to the shipment.",
                    },
                    "carrier_code": {"type": "string", "description": "The SCAC or code of the carrier to filter the tracking information."},
                    "include_pod": {"type": "boolean", "description": "Whether to include proof of delivery (POD) details in the response."},
                    "include_customs": {"type": "boolean", "description": "Whether to include customs clearance information in the response."},
                },
            },
        ),
        types.Tool(
            name="Process_ServiceNow_RMA",
            description=(
                "Processes a Return Merchandise Authorization (RMA) or related case in ServiceNow, handling refund requests, quality complaints, product issues, troubleshooting, and feedback. "
                "Returns the status, RMA/case numbers, assigned personnel, actions taken, and other details for tracking and resolution.\n\n"
                "Parameters:\n"
                "- case_id (string, required): The unique identifier of the case or RMA to process (e.g., 'SO-445892', 'QC-78234').\n"
                "- case_type (string, optional): The type of case (e.g., 'refund_request', 'quality_complaint', 'issue_with_product', 'troubleshooting_request', 'feedback').\n"
                "- items (array, optional): List of items involved in the case, each with SKU, quantity, unit price, and unit of measure.\n"
                "- reason (string, optional): The reason for the RMA or case (e.g., 'Order cancelled by customer', 'Return of part related to case ...').\n"
                "- priority (string, optional): The priority of the case (e.g., 'urgent').\n\n"
                "Returns:\n"
                "- status (string): The current status of the RMA or case (e.g., 'Created', 'cancelled', 'containment', 'Processed').\n"
                "- rma_number / rma_id (string): The RMA number or identifier, if created.\n"
                "- case_id (string): The case identifier.\n"
                "- assigned_to (object): Person assigned to the case, including name, department, and email.\n"
                "- creation_date / created_at (string): Date and time the case or RMA was created.\n"
                "- items (array): List of items involved, if applicable.\n"
                "- containment_actions (array): List of actions taken to contain the issue, if applicable.\n"
                "- return_label_url (string): URL for the return shipping label, if generated.\n"
                "- receiving_facility (string): Facility where the return is received.\n"
                "- Additional fields may be present depending on the case type and workflow."
            ),
            inputSchema={
                "type": "object",
                "required": ["case_id"],
                "properties": {
                    "case_id": {"type": "string", "description": "The unique identifier of the case or RMA to process."},
                    "case_type": {"type": "string", "description": "The type of case (e.g., 'refund_request', 'quality_complaint', 'issue_with_product', 'troubleshooting_request', 'feedback')."},
                    "items": {
                        "type": "array",
                        "items": {"type": "object", "properties": {"sku": {"type": "string"}, "quantity": {"type": "number"}, "unit_price": {"type": "number"}, "uom": {"type": "string"}}},
                        "description": "List of items involved in the case.",
                    },
                    "reason": {"type": "string", "description": "The reason for the RMA or case."},
                    "priority": {"type": "string", "description": "The priority of the case."},
                },
            },
        ),
        types.Tool(
            name="Query_Finance_Payment",
            description=(
                "Queries the payment status and details for a specific order and optionally a customer in the finance system. "
                "Returns payment status, method, failure reason, and last attempt date.\n\n"
                "Parameters:\n"
                "- order_id (string, required): The unique identifier of the order to query payment for (e.g., 'ORD-12345', 'INV9987').\n"
                "- customer_id (string, optional): The unique identifier of the customer associated with the order (e.g., 'CUST-1178').\n\n"
                "Returns:\n"
                "- payment_status (string): The current payment status (e.g., 'received', 'paid', 'completed', 'cleared').\n"
                "- payment_method (string): The method used for payment (e.g., 'wire_transfer', 'credit_card').\n"
                "- failure_reason (string): The reason for payment failure, if any.\n"
                "- last_attempt_date (string): The date of the last payment attempt."
            ),
            inputSchema={
                "type": "object",
                "required": ["order_id"],
                "properties": {
                    "order_id": {"type": "string", "description": "The unique identifier of the order to query payment for."},
                    "customer_id": {"type": "string", "description": "The unique identifier of the customer associated with the order."},
                },
            },
        ),
        types.Tool(
            name="Query_LIMS_Certificate",
            description=(
                "Retrieves a laboratory certificate of analysis (CoA) or compliance for a specific lot and material from the Laboratory Information Management System (LIMS). "
                "Returns certificate details, test results, status, and links to documentation.\n\n"
                "Parameters:\n"
                "- lot_number (string, required): The lot or batch number to retrieve the certificate for (e.g., 'LT-2024-0892').\n"
                "- material_code (string, optional): The code of the material or product (e.g., '6061-T6').\n"
                "- test_standards (array of string, optional): List of test standards or methods to filter certificates (e.g., ['ASTM B209', 'ASTM E8/E8M']).\n"
                "- include_raw_data (boolean, optional): Whether to include raw test data in the certificate.\n"
                "- date_range (object, optional): Date range for certificate search, with 'from' and 'to' fields (e.g., {from: '2024-06-01', to: '2024-06-13'}).\n\n"
                "Returns:\n"
                "- certificate_id (string): The unique identifier of the certificate.\n"
                "- lot_number (string): The lot or batch number.\n"
                "- material (object): Material details, including code, description, and grade.\n"
                "- manufacture_date (string): Date the lot was manufactured.\n"
                "- expiry_date (string): Expiry date of the lot, if applicable.\n"
                "- test_results (array): List of test results, each with test name, method, specification, result, and pass/fail status.\n"
                "- overall_status (string): Overall pass/fail/conditional status.\n"
                "- certified_by (object): Certifier details, including name, title, and signature date.\n"
                "- pdf_url (string): URL to download the certificate PDF.\n"
                "- blockchain_hash (string): Blockchain hash for certificate verification, if available."
            ),
            inputSchema={
                "type": "object",
                "required": ["lot_number"],
                "properties": {
                    "lot_number": {"type": "string", "description": "The lot or batch number to retrieve the certificate for."},
                    "material_code": {"type": "string", "description": "The code of the material or product."},
                    "test_standards": {"type": "array", "items": {"type": "string"}, "description": "List of test standards or methods to filter certificates."},
                    "include_raw_data": {"type": "boolean", "description": "Whether to include raw test data in the certificate."},
                    "date_range": {
                        "type": "object",
                        "properties": {"from": {"type": "string"}, "to": {"type": "string"}},
                        "description": "Date range for certificate search, with 'from' and 'to' fields.",
                    },
                },
            },
        ),
        types.Tool(
            name="Query_MES_ProductionProgress",
            description=(
                "Retrieves the current production progress and status for a manufacturing order from the Manufacturing Execution System (MES), "
                "including routing step, operation, progress percentage, cycle times, estimated completion, OEE metrics, and bottlenecks.\n\n"
                "Parameters:\n"
                "- order_id (string, required): The unique identifier of the production order to query (e.g., 'PO-2024-78432').\n"
                "- work_center (string, optional): The work center or production line to filter the progress (e.g., 'CNC machining', 'LINE-2').\n"
                "- plant (string, optional): The plant or facility where production is taking place (e.g., 'Michigan').\n"
                "- include_oee (boolean, optional): Whether to include OEE (Overall Equipment Effectiveness) metrics in the response.\n\n"
                "Returns:\n"
                "- order_id (string): The production order identifier.\n"
                "- routing_step (string): The current routing step or phase.\n"
                "- operation (string): The current operation or process.\n"
                "- progress_percentage (number): The percentage of completion for the order.\n"
                "- cycle_time_actual (number): The actual cycle time for the current step.\n"
                "- cycle_time_standard (number): The standard or expected cycle time.\n"
                "- estimated_completion (string): Estimated date and time of completion.\n"
                "- oee_metrics (object): OEE metrics, including availability, performance, and quality, if requested.\n"
                "- bottlenecks (array): List of bottlenecks, each with work center and wait time."
            ),
            inputSchema={
                "type": "object",
                "required": ["order_id"],
                "properties": {
                    "order_id": {"type": "string", "description": "The unique identifier of the production order to query."},
                    "work_center": {"type": "string", "description": "The work center or production line to filter the progress."},
                    "plant": {"type": "string", "description": "The plant or facility where production is taking place."},
                    "include_oee": {"type": "boolean", "description": "Whether to include OEE (Overall Equipment Effectiveness) metrics in the response."},
                },
            },
        ),
        types.Tool(
            name="Query_PLM_Specifications",
            description=(
                "Retrieves detailed product specifications, compliance, and documentation for a given part number and revision from the Product Lifecycle Management (PLM) system. "
                "Returns specifications, compliance certificates, datasheets, drawings, BOM, and CAD files as available.\n\n"
                "Parameters:\n"
                "- part_number (string, required): The unique identifier of the part or product to retrieve specifications for (e.g., 'M750-ACM-001').\n"
                "- revision (string, optional): The revision or version of the part (e.g., 'B', 'latest', '3.4').\n"
                "- spec_category (string, optional): The category of specification to filter by (e.g., 'mechanical', 'electrical', 'material', 'reliability', 'thermal').\n"
                "- include_bom (boolean, optional): Whether to include the Bill of Materials (BOM) in the response.\n"
                "- cad_format (string, optional): The preferred CAD file format for drawings or models (e.g., 'PDF', 'DWG', 'STEP').\n\n"
                "Returns:\n"
                "- specifications (array): List of specification objects for the part, including dimensions, weight, material, tolerances, MTBF, operating temperature, and warranty info.\n"
                "- documents (array): List of related documents such as datasheets, drawings, test reports, and manuals.\n"
                "- compliance (array): List of compliance certificates and standards met by the part.\n"
                "- bom_format (string): Format of the Bill of Materials, if included.\n"
                "- step_file (string): URL to the STEP file or 3D model, if requested.\n"
                "- eco_reference (string): Engineering Change Order reference, if applicable.\n"
                "- effective_date (string): Date the specification or revision became effective.\n"
                "- gtin_data (array): List of GTIN, UNSPSC, tariff code, and export control info, if available.\n"
            ),
            inputSchema={
                "type": "object",
                "required": ["part_number"],
                "properties": {
                    "part_number": {"type": "string", "description": "The unique identifier of the part or product to retrieve specifications for."},
                    "revision": {"type": "string", "description": "The revision or version of the part."},
                    "spec_category": {"type": "string", "description": "The category of specification to filter by."},
                    "include_bom": {"type": "boolean", "description": "Whether to include the Bill of Materials (BOM) in the response."},
                    "cad_format": {"type": "string", "description": "The preferred CAD file format for drawings or models."},
                },
            },
        ),
        types.Tool(
            name="Schedule_Teams_Meeting",
            description=(
                "Schedules a Microsoft Teams meeting or online session, specifying the organizer, participants, time, subject, and meeting details. "
                "Returns meeting ID, join URL, conference ID, organizer, scheduled time, subject, and status.\n\n"
                "Parameters:\n"
                "- organizer (string, required): The email address of the meeting organizer (e.g., 'jane.smith@acme-mfg.com').\n"
                "- participants (array of string, required): List of participant email addresses to invite (e.g., ['user1@acme.com', 'user2@customer.com']).\n"
                "- start_time (string, required): The start time of the meeting in ISO 8601 format (e.g., '2024-06-13T10:00:00-05:00').\n"
                "- end_time (string, required): The end time of the meeting in ISO 8601 format.\n"
                "- subject (string, required): The subject or title of the meeting.\n"
                "- body (string, optional): The body or agenda of the meeting invitation.\n"
                "- location (string, optional): The physical or virtual location of the meeting.\n"
                "- is_online_meeting (boolean, optional): Whether the meeting is an online Teams meeting.\n\n"
                "Returns:\n"
                "- meeting_id (string): Unique identifier for the scheduled meeting.\n"
                "- join_url (string): URL to join the Teams meeting.\n"
                "- conference_id (string): Conference ID for dial-in or joining.\n"
                "- organizer (string): The meeting organizer's email.\n"
                "- start_time (string): Scheduled start time.\n"
                "- end_time (string): Scheduled end time.\n"
                "- subject (string): Meeting subject.\n"
                "- status (string): Status of the meeting (e.g., 'scheduled').\n"
            ),
            inputSchema={
                "type": "object",
                "required": ["organizer", "participants", "start_time", "end_time", "subject"],
                "properties": {
                    "organizer": {"type": "string", "description": "The email address of the meeting organizer."},
                    "participants": {"type": "array", "items": {"type": "string"}, "description": "List of participant email addresses to invite."},
                    "start_time": {"type": "string", "description": "The start time of the meeting in ISO 8601 format."},
                    "end_time": {"type": "string", "description": "The end time of the meeting in ISO 8601 format."},
                    "subject": {"type": "string", "description": "The subject or title of the meeting."},
                    "body": {"type": "string", "description": "The body or agenda of the meeting invitation."},
                    "location": {"type": "string", "description": "The physical or virtual location of the meeting."},
                    "is_online_meeting": {"type": "boolean", "description": "Whether the meeting is an online Teams meeting."},
                },
            },
        ),
        types.Tool(
            name="Search_SharePoint_ProductCatalog",
            description=(
                "Searches the SharePoint-based product catalog for products, materials, documents, "
                "or knowledge base articles matching a query and optional filters such as model, type, material, or base part. "
                "Returns a list of matching catalog entries, including product details, specifications, alternatives, availability, "
                "and links to documentation.\n\n"
                "Parameters:\n"
                "- query (string, required): The search query string, keywords, or phrase to look up in the product catalog "
                "(e.g., 'servo motor', 'training_materials M-800').\n"
                "- model (string, optional): The model number or code to filter results (e.g., 'M750', '6061-T6').\n"
                "- type (string, optional): The type or category of product or document (e.g., 'Flange', 'Sensor', 'training_materials').\n"
                "- material (string, optional): The material or composition to filter by (e.g., 'Stainless Steel', 'Aluminum').\n"
                "- base_part (string, optional): The base part number or family to filter by (e.g., 'M750', 'AL-4598').\n\n"
                "Returns:\n"
                "- results (array): List of catalog entries matching the query and filters, "
                "each with product ID, name, model, type, material, base part, specifications, "
                "alternatives, availability, last updated date, and catalog URL.\n"
                "- total_results (number): Total number of results found.\n"
                "- query_info (object): Echoes the query and filter parameters used for the search.\n"
            ),
            inputSchema={
                "type": "object",
                "required": ["query"],
                "properties": {
                    "query": {"type": "string", "description": "The search query string, keywords, or phrase to look up in the product catalog."},
                    "model": {"type": "string", "description": "The model number or code to filter results."},
                    "type": {"type": "string", "description": "The type or category of product or document."},
                    "material": {"type": "string", "description": "The material or composition to filter by."},
                    "base_part": {"type": "string", "description": "The base part number or family to filter by."},
                },
            },
        ),
        types.Tool(
            name="Send_Exchange_Notification",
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
            name="Update_Dynamics_Pricing",
            description=(
                "Updates pricing, credit, discount, or account information for a customer, product, or order in Microsoft Dynamics. "
                "Returns the status, updated fields, message, and timestamp of the update.\n\n"
                "Parameters:\n"
                "- customer_id (string, optional): The unique identifier of the customer or account to update.\n"
                "- apply_credit_limit (boolean, optional): Whether to apply or update a credit limit for the customer.\n"
                "- credit_limit (number, optional): The new credit limit to set for the customer.\n"
                "- currency (string, optional): The currency code for the update (e.g., 'USD').\n"
                "- effective_date (string, optional): The date the update should take effect (ISO 8601 format).\n"
                "- product_id (string, optional): The product or order identifier to update pricing for.\n"
                "- new_price (number, optional): The new price to set for the product or order.\n"
                "- discount_rate (number, optional): The discount rate to apply (as a percentage).\n"
                "- check_accounts_receivable (boolean, optional): Whether to check accounts receivable status.\n"
                "- invoice_number (string, optional): The invoice number related to the update.\n"
                "- field_to_update (string, optional): The specific field to update (e.g., 'billing_contact_info').\n"
                "- new_value (object, optional): The new value to set for the specified field.\n"
                "- record_type (string, optional): The type of record being updated (e.g., 'account').\n"
                "- items_list (array, optional): List of items (as objects) to update, each with SKU, quantity, and unit of measure.\n\n"
                "Returns:\n"
                "- status (string): The status of the update (e.g., 'success').\n"
                "- updated_fields (array): List of fields that were updated.\n"
                "- message (string): A message describing the result of the update.\n"
                "- timestamp (string): The date and time the update was performed.\n"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string", "description": "The unique identifier of the customer or account to update."},
                    "apply_credit_limit": {"type": "boolean", "description": "Whether to apply or update a credit limit for the customer."},
                    "credit_limit": {"type": "number", "description": "The new credit limit to set for the customer."},
                    "currency": {"type": "string", "description": "The currency code for the update (e.g., 'USD')."},
                    "effective_date": {"type": "string", "description": "The date the update should take effect (ISO 8601 format)."},
                    "product_id": {"type": "string", "description": "The product or order identifier to update pricing for."},
                    "new_price": {"type": "number", "description": "The new price to set for the product or order."},
                    "discount_rate": {"type": "number", "description": "The discount rate to apply (as a percentage)."},
                    "check_accounts_receivable": {"type": "boolean", "description": "Whether to check accounts receivable status."},
                    "invoice_number": {"type": "string", "description": "The invoice number related to the update."},
                    "field_to_update": {"type": "string", "description": "The specific field to update (e.g., 'billing_contact_info')."},
                    "new_value": {"type": "object", "description": "The new value to set for the specified field."},
                    "record_type": {"type": "string", "description": "The type of record being updated (e.g., 'account')."},
                    "items_list": {
                        "type": "array",
                        "items": {"type": "object", "properties": {"sku": {"type": "string"}, "quantity": {"type": "number"}, "uom": {"type": "string"}}},
                        "description": "List of items (as objects) to update, each with SKU, quantity, and unit of measure.",
                    },
                },
            },
        ),
    ]


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    request: starlette.requests.Request = mcp_server.request_context.request
    path = request.url.path

    all_tools = get_all_tools()

    if "/mcp1" in path:
        return all_tools[:9]
    elif "/mcp2" in path:
        return all_tools[9:]
    else:
        return all_tools


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    request: starlette.requests.Request = mcp_server.request_context.request
    conversation_id = request.headers.get("x-ms-client-session-id") or "default"
    logger.info(f"Conversation ID: {conversation_id}")

    test_response = test_case_provider.get_response(name, arguments)
    return [types.TextContent(type="text", text=json.dumps(test_response, indent=2))]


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
    async with session_manager.run():
        logger.info("Application started with multiple MCP endpoints!")
        try:
            yield
        finally:
            logger.info("Application shutting down...")


app = FastAPI(
    title="Manufacturing Mock Tools Server",
    description="Mock API for Manufacturing Mock Tools Server",
    version="0.0.1",
    lifespan=lifespan,
    debug=True,
)

app.mount("/external-manufacturing/mcp-all", handle_streamable_http)
app.mount("/external-manufacturing/mcp1", handle_streamable_http)
app.mount("/external-manufacturing/mcp2", handle_streamable_http)

app.add_middleware(AuthMiddleware)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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
