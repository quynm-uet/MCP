import json

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.servicenow import ServiceNowHandler, ServiceNowRMAResponse

with open("src/test_data/servicenow_rma_data.json") as f:
    TEST_CASES = json.load(f)


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return ServiceNowHandler(db)


@pytest.mark.parametrize(
    "case",
    TEST_CASES,
    ids=[c.get("test_case_id", "no_id") for c in TEST_CASES],
)
def test_servicenow_cases(handler, case):
    test_case_id = case["test_case_id"]
    input_data = case["input"]
    output_data = case["output"]
    order_id = input_data.get("related_order") or input_data.get("order_id")
    case_type = input_data.get("case_type", "")
    case_id = input_data.get("case_id", None)
    items = input_data.get("items", None)
    reason = input_data.get("reason", None)
    priority = input_data.get("priority", None)
    expected = {
        "case_id": output_data.get("case_id") or input_data.get("case_id") or f"{input_data.get('related_order', '')}_{input_data.get('case_type', '')}",
        "case_type": input_data.get("case_type", ""),
        "amount": output_data.get("amount", 1),
        "status": output_data.get("status", ""),
        "requested_at": output_data.get("requested_at", ""),
        "reason": input_data.get("reason", ""),
        "refund_eta": output_data.get("refund_eta", ""),
    }
    result = handler.process_servicenow_rma(
        order_id=order_id,
        case_type=case_type,
        case_id=case_id,
        items=items,
        reason=reason,
        priority=priority,
    )
    assert isinstance(result, ServiceNowRMAResponse)
    result_dict = result.model_dump()
    for key in expected:
        assert result_dict[key] == expected[key], f"Mismatch test_case_id {test_case_id} for {key}: {result_dict[key]} != {expected[key]}"
