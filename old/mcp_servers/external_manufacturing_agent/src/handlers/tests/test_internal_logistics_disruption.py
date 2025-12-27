import json

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.internal import (
    InternalLogisticsDisruptionHandler,
    InternalLogisticsDisruptionResult,
)

with open("src/test_data/internal_logistics_disruption_data.json") as f:
    TEST_CASES = json.load(f)


def normalize_output(output):
    if isinstance(output, str):
        output = json.loads(output)
    return {
        "delay_reason": output.get("delay_reason", ""),
        "avg_delay_days": output.get("avg_delay_days", 0),
        "mitigation_plan": output.get("mitigation_plan", ""),
        "force_majeure": output.get("force_majeure", False),
    }


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return InternalLogisticsDisruptionHandler(db)


@pytest.mark.parametrize(
    "case",
    TEST_CASES,
    ids=[c.get("test_case_id", "no_id") for c in TEST_CASES],
)
def test_analyze_logistics_disruption(handler, case):
    input_data = case["input"]
    if isinstance(input_data, str):
        input_data = json.loads(input_data)
    expected = normalize_output(case["output"])
    region = input_data.get("region", "")
    shipping_mode = input_data.get("shipping_mode", "") or ""
    product_ids = input_data.get("product_ids", [])
    urgency_level = input_data.get("urgency_level", "") or ""
    result = handler.analyze_logistics_disruption(
        region=region,
        shipping_mode=shipping_mode,
        product_ids=product_ids,
        urgency_level=urgency_level,
    )
    assert isinstance(result, InternalLogisticsDisruptionResult)
    assert result.dict() == expected
