import json

import pytest
from external_manufacturing_agent.src.database import ExternalManufacturingDatabase
from external_manufacturing_agent.src.handlers.ms_dynamics import (
    MSDynamicsPricingHandler,
)


def normalize_output(output):
    norm = {}
    for k in ["status", "updated_fields", "message", "timestamp"]:
        v = output.get(k)
        if v is None:
            norm[k] = [] if k == "updated_fields" else ""
        else:
            norm[k] = v
    return norm


def load_test_cases():
    with open("src/test_data/ms_dynamics_pricing_data.json") as f:
        data = json.load(f)
    cases = []
    for entry in data:
        cases.append(entry)
    return cases


@pytest.mark.parametrize(
    "case",
    load_test_cases(),
    ids=[c.get("test_case_id", "no_id") for c in load_test_cases()],
)
def test_pricing_update(case):
    db = ExternalManufacturingDatabase()
    handler = MSDynamicsPricingHandler(db)
    input_data = case["input"]
    expected_output = case["output"]
    kwargs = {k: v for k, v in input_data.items() if v is not None}
    assert kwargs, f"Test case {case.get('test_case_id')} has no filter fields (all input fields are None)"
    actual_response = handler.query(**kwargs)
    actual = normalize_output(actual_response.dict())
    expected = normalize_output(expected_output)
    assert actual == expected, f"Mismatch for case {case.get('test_case_id')}:\nActual: {actual}\nExpected: {expected}"
