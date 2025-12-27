import glob
import json
import os

import pytest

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

TOOLS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../test_cases/tools"))
TOOL_JSON_FILES = sorted(glob.glob(os.path.join(TOOLS_DIR, "*.json")))

RESPONSE_PROVIDER_MAP = {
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

ALL_TOOL_CASES = []
for json_path in TOOL_JSON_FILES:
    if "Send_Exchange_Notification" in json_path:
        continue
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
        tool_name = data["tool_name"]
        cases = data.get("test_cases", [])
        for case in cases:
            ALL_TOOL_CASES.append((tool_name, case))

TEST_CASES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../test_cases"))

test_case_loader = TestCaseLoader(TEST_CASES_DIR)
test_case_provider = TestCaseResponseProvider(test_case_loader, RESPONSE_PROVIDER_MAP)


@pytest.mark.parametrize(
    "tool_name,case",
    ALL_TOOL_CASES,
    ids=[f"{tool_name}-{case['test_case_id']}" for tool_name, case in ALL_TOOL_CASES],
)
def test_tool_case(tool_name, case):
    arguments = case["input"]
    expected = case["output"]
    result = test_case_provider.get_response(tool_name, arguments)
    assert result == expected
