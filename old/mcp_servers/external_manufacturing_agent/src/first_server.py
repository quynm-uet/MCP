import json
import logging

from mcp.server.fastmcp import FastMCP

from src.common.utils import handle_exceptions
from src.database import database
from src.handlers.azure_cosmos_db import AzureCosmosDBQMSHandler, QMSComplianceResult
from src.handlers.azure_iot_hub import (
    AzureIoTHubHandler,
    RealTimeProductionProgressResponse,
)
from src.handlers.azure_logic_apps import (
    AzureLogicAppsEDIAs2Handler,
    EDIAS2ConnectionResult,
)
from src.handlers.azure_service_bus import (
    AzureServiceBusQMSHandler,
    QMSNonConformanceOutput,
)
from src.handlers.labware import (
    LabwareLIMSCertificateOutput,
    LabwareLIMSCertificatesHandler,
)
from src.handlers.ms_dynamics import (
    MSDynamicsPricingHandler,
    MSDynamicsWMSHandler,
    PricingUpdateResponse,
    WMSInventoryResponse,
)
from src.handlers.ms_graph import MsGraphMeetingsHandler, TeamsMeetingResult
from src.handlers.power_bi import PowerBIReportHandler, PowerBIReportResult
from src.handlers.sap import OrderStatusResponse, SAPHandler
from src.handlers.servicenow import ServiceNowHandler, ServiceNowRMAResponse
from src.handlers.sharepoint import SharepointHandler, SharePointProductCatalogResponse
from src.handlers.tms import SAPHandler as TMSHandler
from src.handlers.tms import ShipmentTrackingResponse
from src.handlers.windchill import PLMRecommendationResponse, WindchillHandler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("External Manufacturing Intelligence MCP - Part 1", stateless_http=True, json_response=True)

sap_handler = SAPHandler(database)
azure_iot_hub_handler = AzureIoTHubHandler(database)
tms_handler = TMSHandler(database)
servicenow_handler = ServiceNowHandler(database)
sharepoint_handler = SharepointHandler(database)
windchill_handler = WindchillHandler(database)
azure_cosmos_db_qms_handler = AzureCosmosDBQMSHandler(database)
labware_lims_certificates_handler = LabwareLIMSCertificatesHandler(database)
ms_dynamics_wms_handler = MSDynamicsWMSHandler(database)
ms_dynamics_pricing_handler = MSDynamicsPricingHandler(database)
azure_service_bus_qms_handler = AzureServiceBusQMSHandler(database)
azure_logic_apps_edi_as2_handler = AzureLogicAppsEDIAs2Handler(database)
powerbi_report_handler = PowerBIReportHandler(database)
ms_graph_meetings_handler = MsGraphMeetingsHandler(database)


@mcp.tool()
@handle_exceptions
async def get_order_status(
    order_id: str,
    include_history: bool = False,
    include_holds: bool = False,
    plant_code: str | None = None,
) -> OrderStatusResponse:
    """
    Endpoint to get the status of an order.

    Args:
        order_id: Order ID in the format PO-YYYY-NNNNN
        include_history: Boolean flag to include order history
        include_holds: Boolean flag to include order holds
        plant_code: Optional plant code
    Returns:
        Order status information
    """
    return sap_handler.get_order_status(order_id, include_history, include_holds, plant_code)


@mcp.tool()
@handle_exceptions
async def get_real_time_production_progress(
    order_id: str,
    plant: str | None = None,
    include_oee: bool = False,
    work_center: str | None = None,
) -> RealTimeProductionProgressResponse:
    """
    Endpoint to get real-time production progress of an order.

    Args:
        order_id: Order ID in the format PO-YYYY-NNNNN
        plant: Optional plant location
        include_oee: Boolean flag to include OEE metrics
        work_center: Optional work center

    Returns:
        Real-time production progress information
    """
    return azure_iot_hub_handler.get_real_time_production_progress(order_id, plant, include_oee, work_center)


@mcp.tool()
@handle_exceptions
async def get_shipment_tracking(
    order_id: str,
    reference: str = "tracking",
    carrier_code: str | None = None,
    include_pod: bool = False,
    include_customs: bool = False,
) -> ShipmentTrackingResponse:
    """
    Endpoint to get shipment tracking information.

    Args:
        order_id: Order ID to track.
        reference: A string that must be one of ['order', 'tracking', 'container', 'bol'].
        carrier_code: SCAC code of the carrier.
        include_pod: Boolean flag to include proof of delivery.
        include_customs: Boolean flag to include customs information.

    Returns:
        Shipment tracking information.
    """
    return tms_handler.get_shipment_tracking(order_id, reference, carrier_code, include_pod, include_customs)


@mcp.tool()
@handle_exceptions
async def post_servicenow_rma(
    order_id: str,
    case_type: str,
    case_id: str | None = None,
    items: list[dict] = [],
    reason: str | None = None,
    priority: str | None = None,
) -> ServiceNowRMAResponse:
    """
    Endpoint to post ServiceNow RMA information.

    Args:
         order_id: Order ID in the format PO-YYYY-NNNNN
         case_type: Case type of the case
         case_id: Optional case ID
         items: Optional list of items to post
         reason: Optional reason of the case
         priority: Optional priority of the case
    Returns:
        ServiceNow RMA information.
    """
    return servicenow_handler.process_servicenow_rma(
        order_id,
        case_id,
        items,
        reason,
        priority,
        case_type,
    )


@mcp.tool()
@handle_exceptions
async def get_sharepoint_product_catalog(
    query: str | None = None,
    model: str | None = None,
    type: str | None = None,
    material: str | None = None,
    base_part: str | None = None,
) -> SharePointProductCatalogResponse:
    """
    Endpoint to search the SharePoint product catalog.

    Args:
        query: Search query for product ID or name.
        model: Model of the product.
        type: Type of the product.
        material: Material of the product.
        base_part: Base part of the product.

    Returns:
        Product catalog search results.
    """
    return sharepoint_handler.search_sharepoint_product_catalog(query, model, type, material, base_part)


@mcp.tool()
@handle_exceptions
async def get_plm_recommendations(
    part_number: str | None = None,
    spec_category: str | None = None,
    include_bom: bool = False,
    cad_format: str | None = None,
    product_id: str | None = None,
    spec_type: str | None = None,
    revision: str = "latest",
) -> PLMRecommendationResponse:
    """
    Endpoint to get PLM recommendations.

    Args:
        part_number: List of part numbers to search for.
        spec_category: Specification category. ["mechanical", "electrical", "thermal", "material", "reliability"]
        include_bom: Boolean flag to include Bill of Materials.
        cad_format: CAD format. ["STEP", "IGES", "PDF", "DWG"]
        product_id: Product ID.
        spec_type: Specification type.
        revision: Revision of the specification.

    Returns:
        PLM recommendations.
    """
    return windchill_handler.get_plm_recommendations(
        part_number=part_number,
        spec_category=spec_category,
        include_bom=include_bom,
        cad_format=cad_format,
        product_id=product_id,
        spec_type=spec_type,
        revision=revision,
    )


@mcp.tool()
@handle_exceptions
async def get_check_qms_compliance(
    part: str | list[str],
    standard: str | list[str] | None = None,
    scope: str | None = None,
) -> QMSComplianceResult:
    """
    Endpoint to check QMS compliance.
    Args:
        part: Part number(s) as string or JSON list.
        standard: Standard(s) as string or JSON list.
        scope: Scope as string.
    Returns:
        QMSComplianceResult
    """

    def parse_field(val: str):
        if isinstance(val, str):
            val = val.strip()
            if not val:
                return None
            try:
                parsed = json.loads(val)
                if isinstance(parsed, list):
                    return parsed
                return val
            except Exception:
                return val
        elif isinstance(val, list):
            return val
        else:
            raise ValueError(f"Unexpected type {type(val)}")

    parsed_part = parse_field(part)
    parsed_standard = parse_field(standard)
    parsed_scope = scope.strip() or None
    return azure_cosmos_db_qms_handler.check_qms_compliance(
        part=parsed_part,
        standard=parsed_standard,
        scope=parsed_scope,
    )


@mcp.tool()
@handle_exceptions
async def get_ms_dynamics_wms_inventory(
    sku: str | list[str] | None = None,
    warehouse: str | None = None,
    include_incoming: bool = False,
    include_vmi: bool = False,
    lot_controlled: bool = False,
    partner: str | None = None,
    protocol: str | None = None,
    document_types: str | list[str] | None = None,
    test_mode: bool = False,
    connection_type: str | None = None,
    reference: str | None = None,
    carrier_code: str | None = None,
    check_stock_and_price: bool = False,
) -> WMSInventoryResponse:
    """
    Endpoint to get dynamics wms inventory.
    Args:
        sku: SKU.
        warehouse: Warehouse name.
        include_incoming: Include incoming inventory.
        include_vmi: Include VMI inventory.
        lot_controlled: Lot controlled.
        partner: VMI partner.
        protocol: VMI protocol.
        document_types: VMI document types.
        test_mode: VMI test mode.
        connection_type: VMI connection type.
        reference: Reference type (tracking, order, etc.)
        carrier_code: Carrier code.
        check_stock_and_price: Check stock and price flag.
    Returns:
        WMSInventoryResponse
    """
    if isinstance(sku, str):
        try:
            sku_val = json.loads(sku)
            if isinstance(sku_val, list):
                sku = sku_val
        except Exception:
            pass
    if isinstance(document_types, str):
        try:
            document_types_val = json.loads(document_types)
            if isinstance(document_types_val, list):
                document_types = document_types_val
        except Exception:
            pass
    kwargs = dict(
        sku=sku,
        warehouse=warehouse,
        include_incoming=include_incoming,
        include_vmi=include_vmi,
        lot_controlled=lot_controlled,
        partner=partner,
        protocol=protocol,
        document_types=document_types,
        test_mode=test_mode,
        connection_type=connection_type,
        reference=reference,
        carrier_code=carrier_code,
        check_stock_and_price=check_stock_and_price,
    )
    kwargs = {k: v for k, v in kwargs.items() if v is not None}
    return ms_dynamics_wms_handler.query(**kwargs)


@mcp.tool()
@handle_exceptions
async def get_labware_lims_certificate(
    lot_number: str | None = None,
    material_code: str | None = None,
    test_standards: str | list[str] | None = None,
    date_range_from: str | None = None,
    date_range_to: str | None = None,
    include_raw_data: int = 0,
    part_number: str | None = None,
) -> LabwareLIMSCertificateOutput:
    """
    Query LIMS Certificate by input fields.
    Args:
        lot_number: Lot number.
        material_code: Material code.
        test_standards: Test standards.
        date_range_from: Date range from.
        date_range_to: Date range to.
        include_raw_data: Include raw data.
        part_number: Part number.
        Returns:
            LabwareLIMSCertificateOutput
    """
    if isinstance(test_standards, str):
        try:
            test_standards_val = json.loads(test_standards)
            if isinstance(test_standards_val, list):
                test_standards = test_standards_val
        except Exception:
            pass
    result = labware_lims_certificates_handler.get_lims_certificate(
        lot_number=lot_number,
        material_code=material_code,
        test_standards=test_standards,
        date_range_from=date_range_from,
        date_range_to=date_range_to,
        include_raw_data=include_raw_data,
        part_number=part_number,
    )
    return result


@mcp.tool()
@handle_exceptions
async def get_ms_dynamics_pricing(
    product_id: str | None = None,
    new_price: float = 0,
    currency: str | None = None,
    discount_rate: float = 0,
    effective_date: str | None = None,
    customer_id: str | None = None,
    apply_credit_limit: bool = False,
    credit_limit: float = 0,
) -> PricingUpdateResponse:
    """
    Query pricing update test data for MS Dynamics. Returns a standard pricing update response if a matching test case is found.
    Args:
        product_id: Product ID.
        new_price: New price.
        currency: Currency (e.g., USD, EUR)
        discount_rate: Discount rate (percentage)
        effective_date: Effective date (ISO 8601)
        customer_id: Customer ID.
        apply_credit_limit: Apply credit limit.
        credit_limit: Credit limit (optional)
    Returns:
        PricingUpdateResponse
    """
    kwargs = dict(
        product_id=product_id,
        new_price=new_price,
        currency=currency,
        discount_rate=discount_rate,
        effective_date=effective_date,
        customer_id=customer_id,
        apply_credit_limit=apply_credit_limit,
        credit_limit=credit_limit,
    )
    kwargs = {k: v for k, v in kwargs.items() if v is not None}
    return ms_dynamics_pricing_handler.query(**kwargs)


@mcp.tool()
@handle_exceptions
async def create_azure_service_bus_qms_nonconformance(
    classification: str | None = None,
    source: str | None = None,
    reference: str | None = None,
    reference_type: str | None = None,
    reference_id: str | None = None,
    defect_description: str | None = None,
    defect_qty: float = 0,
    sample_size: float = 0,
    spec_requirement: str | None = None,
    actual_result: str | None = None,
    detection_method: str | None = None,
) -> QMSNonConformanceOutput:
    """
    Create Azure Service Bus QMS NonConformance object.
    Args:
        classification: Classification name.
        source: Source name.
        reference: Reference name.
        reference_type: Reference type.
        reference_id: Reference ID.
        defect_description: Defect description.
        defect_qty: Defect quantity.
        sample_size: Sample size.
        spec_requirement: Spec requirement.
        actual_result: Actual result.
        detection_method: Detection method.
        Returns:
            QMSNonConformanceOutput
    """
    if isinstance(reference, str):
        try:
            ref = json.loads(reference)
        except Exception:
            ref = None
    if not ref and reference_type and reference_id:
        ref = {"type": reference_type, "id": reference_id}
    kwargs = dict(
        classification=classification,
        source=source,
        reference=ref,
        defect_description=defect_description,
        defect_qty=defect_qty,
        sample_size=sample_size,
        spec_requirement=spec_requirement,
        actual_result=actual_result,
        detection_method=detection_method,
    )
    kwargs = {k: v for k, v in kwargs.items() if v is not None}
    return azure_service_bus_qms_handler.create_qms_nonconformance(**kwargs)


@mcp.tool()
@handle_exceptions
async def get_azure_logic_apps_query_edi_as2_connection(
    partner: str | None = None,
    protocol: str | None = None,
    document_types: str | None = None,
    test_mode: bool = False,
) -> EDIAS2ConnectionResult:
    """
    Get Azure Logic Apps Query Edi AS2 Connection.
    Args:
        partner: Partner name.
        protocol: Protocol name.
        document_types: Document types.
        test_mode: Test mode.
    Returns:
        EDIAS2ConnectionResult
    """
    return azure_logic_apps_edi_as2_handler.query_edi_as2_connection(
        partner=partner,
        protocol=protocol,
        document_types=document_types,
        test_mode=test_mode,
    )


@mcp.tool()
@handle_exceptions
async def generate_powerbi_report(
    report_type: str | None = None,
    period: str | None = None,
    metrics: list[str] = [],
    format: str | None = None,
    data: str | None = None,
    partner_id: str | None = None,
    dashboard_access_url: str | None = None,
) -> PowerBIReportResult:
    """
    Generate PowerBI Report.
    Args:
        report_type: Report type.
        period: Period.
        metrics: Metrics.
        format: Format.
        data: Data.
        partner_id: Partner ID.
        dashboard_access_url: Dashboard access url.
    Returns:
        PowerBIReportResult
    """
    return powerbi_report_handler.generate_powerbi_report(
        report_type=report_type,
        period=period,
        metrics=metrics,
        format=format,
        data=data,
        partner_id=partner_id,
        dashboard_access_url=dashboard_access_url,
    )


@mcp.tool()
@handle_exceptions
async def post_schedule_teams_meeting(
    organizer: str | None = None,
    participants: list[str] = [],
    start_time: str | None = None,
    end_time: str | None = None,
    subject: str | None = None,
    body: str | None = None,
    location: str | None = None,
    is_online_meeting: bool = False,
) -> TeamsMeetingResult:
    """
    Endpoint to schedule a Teams meeting via MsGraphMeetingsHandler.
    """
    return ms_graph_meetings_handler.schedule_teams_meeting(
        organizer=organizer,
        participants=participants,
        start_time=start_time,
        end_time=end_time,
        subject=subject,
        body=body,
        location=location,
        is_online_meeting=is_online_meeting,
    )
