import logging
from typing import Any

from src.utils import ResponseData

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


def default_parameter_matcher(actual_params: dict, test_params: dict) -> bool:
    for key, test_value in test_params.items():
        actual_value = actual_params.get(key)

        if not test_value and not actual_value:
            continue
        elif not test_value and actual_value:
            continue
        elif test_value and not actual_value:
            return False
        elif actual_value != test_value:
            return False

    return True


def default_response_provider(
    parameters: dict[str, Any], tool_responses: list[ResponseData]
) -> dict | None:
    for response_data in tool_responses:
        if default_parameter_matcher(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id}"
            )
            return response_data.response
    return None


def get_claims_status_response_provider(parameters, tool_responses):
    return default_response_provider(parameters, tool_responses)


def submit_claim_documents_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        def get_nested(d, path):
            for k in path:
                if not isinstance(d, dict) or k not in d:
                    return None
                d = d[k]
            return d

        key_paths = [
            (["member_id"],),
            (["claim_type"],),
            (["provider_info", "provider_npi"],),
            (["provider_info", "service_date"],),
        ]
        for (path,) in key_paths:
            t_val = get_nested(test_params, path)
            if t_val is not None:
                p_val = get_nested(params, path)
                if p_val != t_val:
                    return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {getattr(response_data, 'test_case_id', None)} (by member_id, claim_type, provider_info.provider_npi, provider_info.service_date)"
            )
            return response_data.response
    logger.warning(
        f"No Submit_Claim_Documents test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}"
    )
    return None


def get_claims_eob_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        def extract_date_range(d):
            dr = d.get("date_range")
            if not dr:
                return None, None
            if isinstance(dr, dict):
                if "from" in dr and "to" in dr:
                    return dr["from"], dr["to"]
            return None, None

        if params.get("member_id") != test_params.get("member_id"):
            return False
        t_claim_id = test_params.get("claim_id")
        p_claim_id = params.get("claim_id")
        if t_claim_id:
            if p_claim_id != t_claim_id:
                return False
        p_from, p_to = extract_date_range(params)
        t_from, t_to = extract_date_range(test_params)
        if t_from or t_to:
            if p_from != t_from or p_to != t_to:
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by member_id, claim_id, date_range)"
            )
            return response_data.response
    logger.warning("No Get_Claims_EOB test case matched by key fields.")
    return None


def search_provider_directory_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        def get_nested(d, path):
            for k in path:
                if not isinstance(d, dict) or k not in d:
                    return None
                d = d[k]
            return d

        key_paths = [
            (["specialty"],),
            (["location", "facility_id"],),
            (["location", "address", "zip"],),
            (["location", "address", "city"],),
            (["location", "address", "state"],),
            (["location", "radius_miles"],),
            (["filters", "accepting_new_patients"],),
            (["filters", "network_status"],),
            (["filters", "procedure"],),
            (["filters", "languages"],),
            (["filters", "telehealth"],),
            (["filters", "availability_within_days"],),
            (["filters", "include_ratings"],),
        ]
        for (path,) in key_paths:
            t_val = get_nested(test_params, path)
            if t_val is not None:
                p_val = get_nested(params, path)
                if p_val != t_val:
                    return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {getattr(response_data, 'test_case_id', None)} (by key fields in specialty, location, filters)"
            )
            return response_data.response
    logger.warning(
        f"No Search_Provider_Directory test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}"
    )
    return None


def get_provider_details_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        for key in ["provider_id", "include_quality_metrics"]:
            if params.get(key) != test_params.get(key):
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by provider_id, include_quality_metrics)"
            )
            return response_data.response
    logger.warning("No Get_Provider_Details test case matched by key fields.")
    return None


def get_facility_info_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        for key in ["facility_id", "facility_name"]:
            if params.get(key) != test_params.get(key):
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by facility_id, facility_name)"
            )
            return response_data.response
    logger.warning("No Get_Facility_Info test case matched by key fields.")
    return None


def create_appointment_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        keys = ["provider_id", "member_id", "date", "appointment_type", "clinic_name"]
        for key in keys:
            if key in test_params and key in params:
                if params[key] != test_params[key]:
                    return False
            elif key in test_params and test_params[key] is not None:
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by key fields)"
            )
            return response_data.response
    logger.warning("No Create_Appointment test case matched by key fields.")
    return None


def manage_prescriptions_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        if params.get("member_id") != test_params.get("member_id"):
            return False
        if params.get("action") != test_params.get("action"):
            return False
        test_pd = test_params.get("prescription_details") or {}
        param_pd = params.get("prescription_details") or {}
        test_rxid = test_pd.get("prescription_id")
        if test_rxid is not None:
            if param_pd.get("prescription_id") != test_rxid:
                return False
        test_pharm = test_pd.get("pharmacy") or {}
        test_pharm_id = test_pharm.get("pharmacy_id")
        if test_pharm_id is not None:
            param_pharm_id = (param_pd.get("pharmacy") or {}).get("pharmacy_id")
            if param_pharm_id != test_pharm_id:
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {getattr(response_data, 'test_case_id', None)} (by member_id, action, prescription_id, pharmacy_id)"
            )
            return response_data.response
    logger.warning("No Manage_Prescriptions test case matched by key fields.")
    return None


def get_lab_results_response_provider(parameters, tool_responses):
    return default_response_provider(parameters, tool_responses)


def update_member_info_response_provider(parameters, tool_responses):
    for response_data in tool_responses:
        if parameters.get("member_id") == response_data.parameters.get(
            "member_id"
        ) and parameters.get("effective_date") == response_data.parameters.get(
            "effective_date"
        ):
            logger.info(
                f"Found parameter match in test case {getattr(response_data, 'test_case_id', None)} (by member_id, effective_date)"
            )
            return response_data.response
    logger.warning(
        f"No Update_Member_Info test case matched by member_id and effective_date.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}"
    )
    return None


def manage_id_cards_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        for key in ["member_id", "card_type"]:
            if params.get(key) != test_params.get(key):
                return False
        p_del = params.get("delivery_info", {}) or {}
        t_del = test_params.get("delivery_info", {}) or {}
        p_addr = p_del.get("address", {}) or {}
        t_addr = t_del.get("address", {}) or {}
        for key in t_addr:
            if p_addr.get(key) != t_addr.get(key):
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by member_id, card_type, delivery_info.address)"
            )
            return response_data.response
    logger.warning("No Manage_ID_Cards test case matched by key fields.")
    return None


def get_billing_info_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        def extract_date_range(d):
            dr = d.get("date_range")
            if not dr:
                return None, None
            if isinstance(dr, dict):
                if "from" in dr and "to" in dr:
                    return dr["from"], dr["to"]
                elif "start" in dr and "end" in dr:
                    return dr["start"], dr["end"]
            return None, None

        if params.get("member_id") != test_params.get("member_id"):
            return False
        p_from, p_to = extract_date_range(params)
        t_from, t_to = extract_date_range(test_params)
        if t_from or t_to:
            if p_from != t_from or p_to != t_to:
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by member_id, date_range)"
            )
            return response_data.response
    logger.warning("No Get_Billing_Info test case matched by key fields.")
    return None


def process_payment_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        p_info = params.get("payment_info") or {}
        t_info = test_params.get("payment_info") or {}
        for key in ["member_id", "payment_type"]:
            if params.get(key) != test_params.get(key):
                return False
        for key in ["card_type", "card_last4", "expiry", "billing_zip"]:
            if p_info.get(key) != t_info.get(key):
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {getattr(response_data, 'test_case_id', None)} (by member_id, payment_type, payment_info.card_type, card_last4, expiry, billing_zip)"
            )
            return response_data.response
    logger.warning(
        f"No Process_Payment test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}"
    )
    return None


def setup_payment_plan_response_provider(parameters, tool_responses):
    for response_data in tool_responses:
        if parameters.get("member_id") == response_data.parameters.get("member_id"):
            logger.info(
                f"Found parameter match in test case {getattr(response_data, 'test_case_id', None)} (by member_id)"
            )
            return response_data.response
    logger.warning(
        f"No Setup_Payment_Plan test case matched by member_id.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}"
    )
    return None


def get_coverage_details_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        for key in ["member_id", "service_type", "provider_id"]:
            t_val = test_params.get(key)
            p_val = params.get(key)
            if t_val != p_val:
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by member_id, service_type, provider_id)"
            )
            return response_data.response
    logger.warning("No Get_Coverage_Details test case matched by key fields.")
    return None


def create_prior_auth_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        keys = [
            ("member_id",),
            ("service_details", "procedure"),
            ("service_details", "medication"),
            ("service_details", "diagnosis_code"),
            ("provider_info", "provider_id"),
        ]
        for key_path in keys:

            def get_nested(d, path):
                for k in path:
                    if not isinstance(d, dict) or k not in d:
                        return None
                    d = d[k]
                return d

            p_val = get_nested(params, key_path)
            t_val = get_nested(test_params, key_path)
            if t_val is not None:
                if p_val != t_val:
                    return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by key fields)"
            )
            return response_data.response
    logger.warning("No Create_Prior_Auth test case matched by key fields.")
    return None


def get_wellness_programs_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        if params.get("member_id") != test_params.get("member_id"):
            return False
        if params.get("interests") != test_params.get("interests"):
            return False
        p_loc = params.get("location", {}) or {}
        t_loc = test_params.get("location", {}) or {}
        p_type = p_loc.get("type")
        t_type = t_loc.get("type")
        if p_type == "virtual" or t_type == "virtual":
            if p_type != t_type:
                return False
            return True
        for key in t_loc:
            if p_loc.get(key) != t_loc.get(key):
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by member_id, interests, location)"
            )
            return response_data.response
    logger.warning("No Get_Wellness_Programs test case matched by key fields.")
    return None


def manage_dependents_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        for key in ["member_id", "action", "event_type"]:
            if params.get(key) != test_params.get(key):
                return False
        p_dep = (params.get("dependent_info") or {}).get("dependent_id")
        t_dep = (test_params.get("dependent_info") or {}).get("dependent_id")
        if t_dep is not None:
            if p_dep != t_dep:
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by member_id, action, event_type, dependent_id)"
            )
            return response_data.response
    logger.warning("No Manage_Dependents test case matched by key fields.")
    return None


def send_secure_message_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        def get_nested(d, path):
            for k in path:
                if not isinstance(d, dict) or k not in d:
                    return None
                d = d[k]
            return d

        key_paths = [
            (["member_id"],),
            (["provider_id"],),
            (["message", "subject"],),
            (["message", "body"],),
        ]
        for (path,) in key_paths:
            t_val = get_nested(test_params, path)
            if t_val is not None:
                p_val = get_nested(params, path)
                if p_val != t_val:
                    return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {getattr(response_data, 'test_case_id', None)} (by member_id, provider_id, message.subject, message.body)"
            )
            return response_data.response
    logger.warning(
        f"No Send_Secure_Message test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}"
    )
    return None


def generate_documents_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        keys = [
            ("member_id",),
            ("document_type",),
        ]
        for key_path in keys:

            def get_nested(d, path):
                for k in path:
                    if not isinstance(d, dict) or k not in d:
                        return None
                    d = d[k]
                return d

            p_val = get_nested(params, key_path)
            t_val = get_nested(test_params, key_path)
            if t_val is not None:
                if p_val != t_val:
                    return False
        return True

    seen = {}
    for response_data in tool_responses:
        key = (
            response_data.parameters.get("member_id"),
            response_data.parameters.get("document_type"),
        )
        seen.setdefault(key, 0)
        seen[key] += 1
    non_unique = [k for k, v in seen.items() if v > 1]
    if non_unique:
        logger.warning(
            f"Non-unique member_id + document_type combinations found: {non_unique}. Consider using 'parameters' for disambiguation."
        )

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by member_id, document_type)"
            )
            return response_data.response
    logger.warning("No Generate_Documents test case matched by key fields.")
    return None


def get_emergency_care_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        for key in ["care_type", "urgency"]:
            if params.get(key) != test_params.get(key):
                return False
        p_loc = params.get("location", {}) or {}
        t_loc = test_params.get("location", {}) or {}
        p_addr = (p_loc.get("address") or "").strip().lower()
        t_addr = (t_loc.get("address") or "").strip().lower()
        if p_addr == "current location" or t_addr == "current location":
            return True
        if p_addr != t_addr:
            return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by care_type, urgency, location)"
            )
            return response_data.response
    logger.warning("No Get_Emergency_Care test case matched by key fields.")
    return None


def file_appeal_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        keys = [
            ("member_id",),
            ("claim_id",),
            ("appeal_info", "appeal_reason"),
            ("appeal_info", "case_type"),
        ]
        for key_path in keys:

            def get_nested(d, path):
                for k in path:
                    if not isinstance(d, dict) or k not in d:
                        return None
                    d = d[k]
                return d

            p_val = get_nested(params, key_path)
            t_val = get_nested(test_params, key_path)
            if t_val is not None:
                if p_val != t_val:
                    return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by key fields)"
            )
            return response_data.response
    logger.warning("No File_Appeal test case matched by key fields.")
    return None


def manage_portal_access_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        if params.get("member_id") != test_params.get("member_id"):
            logger.debug(
                f"member_id mismatch: {params.get('member_id')} != {test_params.get('member_id')}"
            )
            return False
        if params.get("issue_type") != test_params.get("issue_type"):
            logger.debug(
                f"issue_type mismatch: {params.get('issue_type')} != {test_params.get('issue_type')}"
            )
            return False
        test_email = (test_params.get("contact_info") or {}).get("email")
        param_email = (params.get("contact_info") or {}).get("email")
        if test_email is not None:
            if param_email != test_email:
                logger.debug(f"email mismatch: {param_email} != {test_email}")
                return False
        return True

    found = False
    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by member_id, issue_type, contact_info.email)"
            )
            found = True
            return response_data.response
    if not found:
        logger.warning(
            f"No Manage_Portal_Access test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}"
        )
    return None


def get_health_records_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        for key in ["member_id", "record_type"]:
            if params.get(key) != test_params.get(key):
                return False

        def extract_date_range(d):
            dr = d.get("date_range")
            if not dr:
                return None, None
            if isinstance(dr, dict):
                if "from" in dr and "to" in dr:
                    return dr["from"], dr["to"]
            return None, None

        p_from, p_to = extract_date_range(params)
        t_from, t_to = extract_date_range(test_params)
        if t_from or t_to:
            if p_from != t_from or p_to != t_to:
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {response_data.test_case_id} (by member_id, record_type, date_range)"
            )
            return response_data.response
    logger.warning("No Get_Health_Records test case matched by key fields.")
    return None


def calculate_costs_response_provider(parameters, tool_responses):
    return default_response_provider(parameters, tool_responses)


def modify_appointment_response_provider(parameters, tool_responses):
    def key_match(params, test_params):
        for key in ["member_id", "appointment_id", "action"]:
            if params.get(key) != test_params.get(key):
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(
                f"Found parameter match in test case {getattr(response_data, 'test_case_id', None)} (by member_id, appointment_id, action)"
            )
            return response_data.response
    logger.warning(
        f"No Modify_Appointment test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}"
    )
    return None
