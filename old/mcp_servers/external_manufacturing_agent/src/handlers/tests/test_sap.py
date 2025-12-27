import json

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.sap import OrderStatusResponse, SAPHandler

with open("src/test_data/sap_orders_data.json") as f:
    TEST_CASES = json.load(f)


def normalize_output(output):
    return {
        "order_id": output.get("order_id", None),
        "creation_date": output.get("creation_date", ""),
        "status": output.get("status", None),
        "items": output.get("items", []),
        "holds": output.get("holds", []),
    }


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return SAPHandler(db)


@pytest.mark.parametrize(
    "case",
    TEST_CASES,
    ids=[c.get("test_case_id", "no_id") for c in TEST_CASES],
)
def test_get_order_status(handler, case):
    test_case_id = case.get("test_case_id", "")
    input_data = case["input"]
    expected = normalize_output(case["output"])
    order_id = input_data.get("order_id")
    include_history = input_data.get("include_history", False)
    include_holds = input_data.get("include_holds", False)
    plant_code = input_data.get("plant_code", None)
    result = handler.get_order_status(
        order_id=order_id,
        include_history=include_history,
        include_holds=include_holds,
        plant_code=plant_code,
    )
    assert isinstance(result, OrderStatusResponse)
    result_dict = result.model_dump()
    for key in expected:
        if expected[key] is None:
            assert result_dict[key] in (None, ""), f"Mismatch for test_case_id {test_case_id} for {key}: {result_dict[key]} != {expected[key]}"
        else:
            assert result_dict[key] == expected[key], f"Mismatch for test_case_id {test_case_id} for {key}: {result_dict[key]} != {expected[key]}"
