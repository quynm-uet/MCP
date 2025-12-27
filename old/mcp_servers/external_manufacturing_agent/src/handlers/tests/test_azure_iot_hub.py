import json

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.azure_iot_hub import (
    AzureIoTHubHandler,
    RealTimeProductionProgressResponse,
)

with open("src/test_data/azure_iot_hub_production_progress_data.json") as f:
    TEST_CASES = json.load(f)


def normalize_output(output, include_oee):
    return {
        "order_id": output.get("order_id", None),
        "routing_step": output.get("routing_step", None),
        "operation": output.get("operation", None),
        "progress_percentage": output.get("progress_percentage", None),
        "cycle_time_actual": output.get("cycle_time_actual", None),
        "cycle_time_standard": output.get("cycle_time_standard", None),
        "estimated_completion": output.get("estimated_completion", None),
        "bottlenecks": output.get("bottlenecks", []),
        "oee_metrics": output.get("oee_metrics", {}) if include_oee else {},
    }


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return AzureIoTHubHandler(db)


@pytest.mark.parametrize(
    "case",
    TEST_CASES,
    ids=[c.get("test_case_id", "no_id") for c in TEST_CASES],
)
def test_get_real_time_production_progress(handler, case):
    test_case_id = case.get("test_case_id", "")
    input_data = case["input"]
    output_data = case["output"]
    order_id = input_data.get("order_id", "")
    plant = input_data.get("plant", None)
    include_oee = input_data.get("include_oee", False)
    work_center = input_data.get("work_center", None)
    expected = normalize_output(output_data, include_oee)
    result = handler.get_real_time_production_progress(
        order_id=order_id,
        plant=plant,
        include_oee=include_oee,
        work_center=work_center,
    )
    assert isinstance(result, RealTimeProductionProgressResponse)
    result_dict = result.model_dump()
    if result_dict["estimated_completion"] is None:
        result_dict["estimated_completion"] = ""
    if expected["cycle_time_actual"] is None:
        expected["cycle_time_actual"] = 0.0
    if expected["cycle_time_standard"] is None:
        expected["cycle_time_standard"] = 0.0
    for key in expected:
        if expected[key] is None:
            assert result_dict[key] in (None, ""), f"Mismatch test_case_id {test_case_id} for {key}: {result_dict[key]} != {expected[key]}"
        else:
            assert result_dict[key] == expected[key], f"Mismatch test_case_id {test_case_id} for {key}: {result_dict[key]} != {expected[key]}"
