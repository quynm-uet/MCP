import json
import os

import pytest
from external_manufacturing_agent.src.database import ExternalManufacturingDatabase
from external_manufacturing_agent.src.handlers.ms_dynamics import (
    MSDynamicsWMSHandler,
    replace_none_with_empty,
)

DATA_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "..",
        "test_data",
        "ms_dynamics_wms_data.json",
    )
)
with open(DATA_PATH) as f:
    test_cases = json.load(f)


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return MSDynamicsWMSHandler(db)


@pytest.mark.parametrize(
    "case",
    test_cases,
    ids=[c.get("test_case_id", "no_id") for c in test_cases],
)
def test_all_ms_dynamics_wms_cases(handler, case):
    input_data = case.get("input", {})
    expected_output = case.get("output", None)
    expected_output_clean = replace_none_with_empty(expected_output)
    result = handler.query(**input_data)
    assert result.dict() == expected_output_clean, f"Failed for test_case_id={case.get('test_case_id')}"
