import logging
import random
from datetime import datetime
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


def default_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    for response_data in tool_responses:
        if default_parameter_matcher(parameters, response_data.parameters):
            logger.info(f"Found parameter match in test case {response_data.test_case_id}")
            return response_data.response
    return None


def analyze_logistics_disruption_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def key_match(params, test_params):
        if params.get("region") != test_params.get("region"):
            return False
        if "product_ids" in test_params:
            if set(params.get("product_ids", [])) != set(test_params.get("product_ids", [])):
                return False
        if "urgency_level" in test_params:
            if params.get("urgency_level") != test_params.get("urgency_level"):
                return False
        if "shipping_mode" in test_params:
            if params.get("shipping_mode") != test_params.get("shipping_mode"):
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(f"Found parameter match in test case {response_data.test_case_id} (by region, product_ids, urgency_level, shipping_mode)")
            return response_data.response
    logger.warning(f"No Analyze_Logistics_Disruption test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def check_qms_compliance_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def key_match(params, test_params):
        if set(params.get("standard", [])) != set(test_params.get("standard", [])):
            return False
        if params.get("scope") != test_params.get("scope"):
            return False
        if "part" in test_params:
            if set(params.get("part", [])) != set(test_params.get("part", [])):
                return False
        return True

    for response_data in tool_responses:
        if key_match(parameters, response_data.parameters):
            logger.info(f"Found parameter match in test case {response_data.test_case_id} (by standard, scope, part)")
            return response_data.response
    logger.warning(f"No Check_QMS_Compliance test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def check_wms_inventory_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def strong_match(params, test_params):
        if set(params.get("sku", [])) != set(test_params.get("sku", [])):
            return False
        if params.get("warehouse") != test_params.get("warehouse"):
            return False
        if params.get("lot_controlled") != test_params.get("lot_controlled"):
            return False
        for opt in ["include_incoming", "include_vmi", "check_stock_and_price"]:
            if opt in test_params and params.get(opt) != test_params.get(opt):
                return False
        return True

    def partial_sku_match(params, test_params):
        input_skus = set(params.get("sku", []))
        test_skus = set(test_params.get("sku", []))
        if not input_skus.intersection(test_skus):
            return False
        if params.get("warehouse") != test_params.get("warehouse"):
            return False
        if params.get("lot_controlled") != test_params.get("lot_controlled"):
            return False
        return True

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by sku, warehouse, lot_controlled, all fields)")
            return response_data.response

    for response_data in tool_responses:
        if partial_sku_match(parameters, response_data.parameters):
            logger.info(f"Found partial SKU match in test case {response_data.test_case_id} (at least one SKU, warehouse, lot_controlled)")
            return response_data.response

    logger.warning(f"No Check_WMS_Inventory test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def configure_edi_as2_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def strong_match(params, test_params):
        if params.get("partner") != test_params.get("partner"):
            return False
        if set(params.get("document_types", [])) != set(test_params.get("document_types", [])):
            return False
        if params.get("test_mode") != test_params.get("test_mode"):
            return False
        return True

    def partial_document_type_match(params, test_params):
        input_docs = set(params.get("document_types", []))
        test_docs = set(test_params.get("document_types", []))
        if not input_docs.intersection(test_docs):
            return False
        if params.get("partner") != test_params.get("partner"):
            return False
        if params.get("test_mode") != test_params.get("test_mode"):
            return False
        return True

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by partner, document_types, test_mode)")
            return response_data.response

    for response_data in tool_responses:
        if partial_document_type_match(parameters, response_data.parameters):
            logger.info(f"Found partial document_types match in test case {response_data.test_case_id} (at least one document_type, partner, test_mode)")
            return response_data.response

    logger.warning(f"No Configure_EDI_AS2 test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def create_qms_non_conformance_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def strong_match(params, test_params):
        ref1 = params.get("reference", {})
        ref2 = test_params.get("reference", {})
        return (
            params.get("classification") == test_params.get("classification")
            and params.get("source") == test_params.get("source")
            and ref1.get("type") == ref2.get("type")
            and ref1.get("id") == ref2.get("id")
        )

    def partial_match(params, test_params):
        ref1 = params.get("reference", {})
        ref2 = test_params.get("reference", {})
        return params.get("classification") == test_params.get("classification") and params.get("source") == test_params.get("source") and ref1.get("type") == ref2.get("type")

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by classification, source, reference.type, reference.id)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (by classification, source, reference.type)")
            return response_data.response

    logger.warning(f"No Create_QMS_NonConformance test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def generate_powerbi_report_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def strong_match(params, test_params):
        if params.get("report_type") != test_params.get("report_type"):
            return False
        if params.get("period") != test_params.get("period"):
            return False
        if set(params.get("metrics", [])) != set(test_params.get("metrics", [])):
            return False
        if params.get("format", "").lower() != test_params.get("format", "").lower():
            return False
        data1 = params.get("data", {})
        data2 = test_params.get("data", {})
        for k, v in data2.items():
            if k not in data1 or data1[k] != v:
                return False
        return True

    def partial_match(params, test_params):
        if params.get("report_type") != test_params.get("report_type"):
            return False
        if params.get("period") != test_params.get("period"):
            return False
        if not set(params.get("metrics", [])).intersection(set(test_params.get("metrics", []))):
            return False
        return True

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by report_type, period, metrics, format, data)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (by report_type, period, at least one metric)")
            return response_data.response

    logger.warning(f"No Generate_PowerBI_Report test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def get_sap_order_status_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def strong_match(params, test_params):
        return (
            params.get("order_id") == test_params.get("order_id")
            and params.get("include_history") == test_params.get("include_history")
            and params.get("include_holds") == test_params.get("include_holds")
        )

    def partial_match(params, test_params):
        return params.get("order_id") == test_params.get("order_id")

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by order_id, include_history, include_holds)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (by order_id)")
            return response_data.response

    logger.warning(f"No Get_SAP_OrderStatus test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def get_tms_shipment_tracking_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def normalize_ref_value(val):
        if isinstance(val, str) and "," in val:
            return set([v.strip() for v in val.split(",")])
        elif isinstance(val, str):
            return set([val.strip()])
        return set()

    def strong_match(params, test_params):
        ref1 = params.get("reference", {})
        ref2 = test_params.get("reference", {})
        if ref1.get("type") != ref2.get("type"):
            return False
        if normalize_ref_value(ref1.get("value")) != normalize_ref_value(ref2.get("value")):
            return False
        if "carrier_code" in test_params or "carrier_code" in params:
            if params.get("carrier_code") != test_params.get("carrier_code"):
                return False
        if "include_pod" in test_params or "include_pod" in params:
            if params.get("include_pod") != test_params.get("include_pod"):
                return False
        if "include_customs" in test_params or "include_customs" in params:
            if params.get("include_customs") != test_params.get("include_customs"):
                return False
        return True

    def partial_match(params, test_params):
        ref1 = params.get("reference", {})
        ref2 = test_params.get("reference", {})
        # At least one of reference.value, carrier_code, or reference.type matches
        ref_val_match = bool(normalize_ref_value(ref1.get("value")).intersection(normalize_ref_value(ref2.get("value"))))
        carrier_code_match = params.get("carrier_code") and params.get("carrier_code") == test_params.get("carrier_code")
        ref_type_match = ref1.get("type") and ref1.get("type") == ref2.get("type")
        return ref_val_match or carrier_code_match or ref_type_match

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by reference.type, reference.value, carrier_code, include_pod, include_customs)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (at least one of reference.value, carrier_code, reference.type)")
            return response_data.response

    logger.warning(f"No Get_TMS_ShipmentTracking test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def process_servicenow_rma_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def items_set(items):
        if not items:
            return set()
        return set(tuple(sorted(i.items())) for i in items)

    def strong_match(params, test_params):
        if params.get("case_id") != test_params.get("case_id"):
            return False
        if "case_type" in test_params or "case_type" in params:
            if params.get("case_type") != test_params.get("case_type"):
                return False
        if "priority" in test_params or "priority" in params:
            if params.get("priority") != test_params.get("priority"):
                return False
        if "items" in test_params or "items" in params:
            if items_set(params.get("items")) != items_set(test_params.get("items")):
                return False
        if "reason" in test_params or "reason" in params:
            if params.get("reason") != test_params.get("reason"):
                return False
        return True

    def partial_match(params, test_params):
        matches = 0
        if params.get("case_id") and params.get("case_id") == test_params.get("case_id"):
            matches += 1
        if params.get("case_type") and params.get("case_type") == test_params.get("case_type"):
            matches += 1
        if params.get("priority") and params.get("priority") == test_params.get("priority"):
            matches += 1
        if params.get("reason") and params.get("reason") == test_params.get("reason"):
            matches += 1
        if params.get("items") and test_params.get("items"):
            if items_set(params.get("items")).intersection(items_set(test_params.get("items"))):
                matches += 1
        return matches > 0

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by case_id, case_type, priority, items, reason)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (at least one of case_id, case_type, priority, items, reason)")
            return response_data.response

    logger.warning(f"No Process_ServiceNow_RMA test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def query_finance_payment_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def strong_match(params, test_params):
        if params.get("order_id") != test_params.get("order_id"):
            return False
        if "customer_id" in test_params or "customer_id" in params:
            if params.get("customer_id") != test_params.get("customer_id"):
                return False
        return True

    def partial_match(params, test_params):
        if params.get("order_id") and params.get("order_id") == test_params.get("order_id"):
            return True
        if params.get("customer_id") and params.get("customer_id") == test_params.get("customer_id"):
            return True
        return False

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by order_id, customer_id)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (by order_id or customer_id)")
            return response_data.response

    logger.warning(f"No Query_Finance_Payment test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def query_lims_certificate_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def strong_match(params, test_params):
        if params.get("lot_number") != test_params.get("lot_number"):
            return False
        if "material_code" in test_params or "material_code" in params:
            if params.get("material_code") != test_params.get("material_code"):
                return False
        if "test_standards" in test_params or "test_standards" in params:
            if set(params.get("test_standards", [])) != set(test_params.get("test_standards", [])):
                return False
        if "include_raw_data" in test_params or "include_raw_data" in params:
            if params.get("include_raw_data") != test_params.get("include_raw_data"):
                return False
        if "date_range" in test_params or "date_range" in params:
            dr1 = params.get("date_range", {})
            dr2 = test_params.get("date_range", {})
            if dr1.get("from") != dr2.get("from") or dr1.get("to") != dr2.get("to"):
                return False
        return True

    def partial_match(params, test_params):
        if params.get("lot_number") and params.get("lot_number") == test_params.get("lot_number"):
            return True
        if params.get("material_code") and params.get("material_code") == test_params.get("material_code"):
            return True
        if params.get("test_standards") and test_params.get("test_standards"):
            if set(params.get("test_standards", [])).intersection(set(test_params.get("test_standards", []))):
                return True
        return False

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by lot_number, material_code, test_standards, include_raw_data, date_range)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (at least one of lot_number, material_code, test_standards)")
            return response_data.response

    logger.warning(f"No Query_LIMS_Certificate test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def query_mes_production_progress_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def strong_match(params, test_params):
        if params.get("order_id") != test_params.get("order_id"):
            return False
        if "work_center" in test_params or "work_center" in params:
            if params.get("work_center") != test_params.get("work_center"):
                return False
        if "plant" in test_params or "plant" in params:
            if params.get("plant") != test_params.get("plant"):
                return False
        if "include_oee" in test_params or "include_oee" in params:
            if params.get("include_oee") != test_params.get("include_oee"):
                return False
        return True

    def partial_match(params, test_params):
        if params.get("order_id") and params.get("order_id") == test_params.get("order_id"):
            return True
        if params.get("work_center") and params.get("work_center") == test_params.get("work_center"):
            return True
        if params.get("plant") and params.get("plant") == test_params.get("plant"):
            return True
        return False

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by order_id, work_center, plant, include_oee)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (at least one of order_id, work_center, plant)")
            return response_data.response

    logger.warning(f"No Query_MES_ProductionProgress test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def query_plm_specifications_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def strong_match(params, test_params):
        if params.get("part_number") != test_params.get("part_number"):
            return False
        if "revision" in test_params or "revision" in params:
            if params.get("revision") != test_params.get("revision"):
                return False
        if "spec_category" in test_params or "spec_category" in params:
            if params.get("spec_category") != test_params.get("spec_category"):
                return False
        if "include_bom" in test_params or "include_bom" in params:
            if params.get("include_bom") != test_params.get("include_bom"):
                return False
        if "cad_format" in test_params or "cad_format" in params:
            if params.get("cad_format") != test_params.get("cad_format"):
                return False
        return True

    def partial_match(params, test_params):
        if params.get("part_number") and params.get("part_number") == test_params.get("part_number"):
            return True
        if params.get("revision") and params.get("revision") == test_params.get("revision"):
            return True
        if params.get("spec_category") and params.get("spec_category") == test_params.get("spec_category"):
            return True
        if params.get("include_bom") is not None and params.get("include_bom") == test_params.get("include_bom"):
            return True
        if params.get("cad_format") and params.get("cad_format") == test_params.get("cad_format"):
            return True
        return False

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by part_number, revision, spec_category, include_bom, cad_format)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (at least one of part_number, revision, spec_category, include_bom, cad_format)")
            return response_data.response

    logger.warning(f"No Query_PLM_Specifications test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def schedule_teams_meeting_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def normalize_participants(val):
        return set(val or [])

    def strong_match(params, test_params):
        if params.get("organizer") != test_params.get("organizer"):
            return False
        if set(params.get("participants", [])) != set(test_params.get("participants", [])):
            return False
        if params.get("start_time") != test_params.get("start_time"):
            return False
        if params.get("end_time") != test_params.get("end_time"):
            return False
        if params.get("subject") != test_params.get("subject"):
            return False
        if "is_online_meeting" in test_params or "is_online_meeting" in params:
            if params.get("is_online_meeting") != test_params.get("is_online_meeting"):
                return False
        return True

    def partial_match(params, test_params):
        if params.get("organizer") and params.get("organizer") == test_params.get("organizer"):
            return True
        if params.get("participants") and test_params.get("participants"):
            if set(params.get("participants", [])).intersection(set(test_params.get("participants", []))):
                return True
        if params.get("start_time") and params.get("start_time") == test_params.get("start_time"):
            return True
        if params.get("end_time") and params.get("end_time") == test_params.get("end_time"):
            return True
        if params.get("subject") and params.get("subject") == test_params.get("subject"):
            return True
        if params.get("is_online_meeting") is not None and params.get("is_online_meeting") == test_params.get("is_online_meeting"):
            return True
        return False

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by organizer, participants, start_time, end_time, subject, is_online_meeting)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (at least one of organizer, any participant, start_time, end_time, subject, is_online_meeting)")
            return response_data.response

    logger.warning(f"No Schedule_Teams_Meeting test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def search_sharepoint_productcatalog_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def normalize_words(s):
        if not s:
            return set()
        return set(w.lower() for w in str(s).replace(",", " ").replace("-", " ").split())

    def strong_match(params, test_params):
        # Query: at least one word in input query matches at least one word in test_params query
        input_query_words = normalize_words(params.get("query"))
        test_query_words = normalize_words(test_params.get("query"))
        if not input_query_words or not test_query_words:
            return False
        if not input_query_words.intersection(test_query_words):
            return False
        for key in ["model", "type", "material", "base_part"]:
            if key in test_params or key in params:
                if params.get(key) != test_params.get(key):
                    return False
        return True

    def partial_match(params, test_params):
        input_query_words = normalize_words(params.get("query"))
        test_query_words = normalize_words(test_params.get("query"))
        if input_query_words and test_query_words and input_query_words.intersection(test_query_words):
            return True
        for key in ["model", "type", "material", "base_part"]:
            if params.get(key) and params.get(key) == test_params.get(key):
                return True
        return False

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by query, model, type, material, base_part)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (at least one word in query, or model/type/material/base_part)")
            return response_data.response

    logger.warning(f"No Search_SharePoint_ProductCatalog test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None


def generate_message_id() -> str:
    return f"NTF-{random.randint(10000, 99999)}"


def send_exchange_notification_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    return {
        "message_id": generate_message_id(),
        "sent": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "delivery_status": "delivered",
        "read_receipt": True,
    }


def update_dynamics_pricing_response_provider(parameters: dict[str, Any], tool_responses: list[ResponseData]) -> dict | None:
    def items_list_set(items):
        if not items:
            return set()
        return set(tuple(sorted(i.items())) for i in items)

    def strong_match(params, test_params):
        for key in ["customer_id", "product_id", "apply_credit_limit", "credit_limit", "currency", "effective_date", "discount_rate", "new_price", "invoice_number", "field_to_update", "record_type"]:
            if key in test_params or key in params:
                if params.get(key) != test_params.get(key):
                    return False
        if "items_list" in test_params or "items_list" in params:
            if items_list_set(params.get("items_list")) != items_list_set(test_params.get("items_list")):
                return False
        return True

    def partial_match(params, test_params):
        for key in ["customer_id", "product_id", "apply_credit_limit", "credit_limit", "currency", "effective_date", "discount_rate", "new_price", "invoice_number", "field_to_update", "record_type"]:
            if params.get(key) and params.get(key) == test_params.get(key):
                return True
        if params.get("items_list") and test_params.get("items_list"):
            if items_list_set(params.get("items_list")).intersection(items_list_set(test_params.get("items_list"))):
                return True
        return False

    for response_data in tool_responses:
        if strong_match(parameters, response_data.parameters):
            logger.info(f"Found strong parameter match in test case {response_data.test_case_id} (by all key fields)")
            return response_data.response

    for response_data in tool_responses:
        if partial_match(parameters, response_data.parameters):
            logger.info(f"Found partial match in test case {response_data.test_case_id} (at least one key field or items_list)")
            return response_data.response

    logger.warning(f"No Update_Dynamics_Pricing test case matched by key fields.\nInput: {parameters}\nTest cases: {[r.parameters for r in tool_responses]}")
    return None
