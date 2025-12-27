import json

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.azure_service_bus import (
    AzureServiceBusQMSHandler,
    replace_none_with_empty,
)


def load_test_cases():
    with open("src/test_data/azure_service_bus_reports_data.json") as f:
        data = json.load(f)
    filtered = []
    for entry in data:
        input_data = entry.get("input", {})
        entry["input"] = input_data
        filtered.append(entry)
    return filtered


test_cases = load_test_cases()


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return AzureServiceBusQMSHandler(db)


def normalize_output(output):
    norm = replace_none_with_empty(output)
    if "cost_impact" in norm:
        norm["cost_impact"] = str(norm["cost_impact"]) if norm["cost_impact"] != "" else ""
    return norm


@pytest.mark.parametrize(
    "case",
    test_cases,
    ids=[c.get("test_case_id", "no_id") for c in test_cases],
)
def test_azure_service_bus_qms_case(handler, case):
    input_data = case.get("input", {})
    expected_output = case.get("output", None)
    kwargs = dict(input_data)
    if "reference" in kwargs and isinstance(kwargs["reference"], dict):
        kwargs["reference"] = dict(kwargs["reference"])
    kwargs = {k: v for k, v in kwargs.items() if v is not None}
    expected_output_clean = normalize_output(expected_output)
    result = handler.create_qms_nonconformance(**kwargs)
    assert result.dict() == expected_output_clean, f"Failed for test_case_id={case.get('test_case_id')}"
