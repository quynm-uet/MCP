import glob
import json
import os

import pytest

from src.tools import (
    calculate_costs_response_provider,
    create_appointment_response_provider,
    create_prior_auth_response_provider,
    file_appeal_response_provider,
    generate_documents_response_provider,
    get_billing_info_response_provider,
    get_claims_eob_response_provider,
    get_claims_status_response_provider,
    get_coverage_details_response_provider,
    get_emergency_care_response_provider,
    get_facility_info_response_provider,
    get_health_records_response_provider,
    get_lab_results_response_provider,
    get_provider_details_response_provider,
    get_wellness_programs_response_provider,
    manage_dependents_response_provider,
    manage_id_cards_response_provider,
    manage_portal_access_response_provider,
    manage_prescriptions_response_provider,
    modify_appointment_response_provider,
    process_payment_response_provider,
    search_provider_directory_response_provider,
    send_secure_message_response_provider,
    setup_payment_plan_response_provider,
    submit_claim_documents_response_provider,
    update_member_info_response_provider,
)
from src.utils import TestCaseLoader, TestCaseResponseProvider

TOOLS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../test_cases/tools")
)
TOOL_JSON_FILES = sorted(glob.glob(os.path.join(TOOLS_DIR, "*.json")))

RESPONSE_PROVIDER_MAP = {
    "Get_Claims_Status": get_claims_status_response_provider,
    "Submit_Claim_Documents": submit_claim_documents_response_provider,
    "Get_Claims_EOB": get_claims_eob_response_provider,
    "Search_Provider_Directory": search_provider_directory_response_provider,
    "Get_Provider_Details": get_provider_details_response_provider,
    "Get_Facility_Info": get_facility_info_response_provider,
    "Create_Appointment": create_appointment_response_provider,
    "Manage_Prescriptions": manage_prescriptions_response_provider,
    "Get_Lab_Results": get_lab_results_response_provider,
    "Update_Member_Info": update_member_info_response_provider,
    "Manage_ID_Cards": manage_id_cards_response_provider,
    "Get_Billing_Info": get_billing_info_response_provider,
    "Process_Payment": process_payment_response_provider,
    "Setup_Payment_Plan": setup_payment_plan_response_provider,
    "Get_Coverage_Details": get_coverage_details_response_provider,
    "Create_Prior_Auth": create_prior_auth_response_provider,
    "Get_Wellness_Programs": get_wellness_programs_response_provider,
    "Manage_Dependents": manage_dependents_response_provider,
    "Send_Secure_Message": send_secure_message_response_provider,
    "Generate_Documents": generate_documents_response_provider,
    "Get_Emergency_Care": get_emergency_care_response_provider,
    "File_Appeal": file_appeal_response_provider,
    "Manage_Portal_Access": manage_portal_access_response_provider,
    "Get_Health_Records": get_health_records_response_provider,
    "Calculate_Costs": calculate_costs_response_provider,
    "Modify_Appointment": modify_appointment_response_provider,
}

ALL_TOOL_CASES = []
for json_path in TOOL_JSON_FILES:
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
        tool_name = data["tool_name"]
        cases = data.get("test_cases", [])
        for case in cases:
            ALL_TOOL_CASES.append((tool_name, case))

TEST_CASES_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../test_cases")
)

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
