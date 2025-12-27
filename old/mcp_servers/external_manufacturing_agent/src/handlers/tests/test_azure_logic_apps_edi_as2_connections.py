import json

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.azure_logic_apps import AzureLogicAppsEDIAs2Handler


def normalize(val):
    if val is None:
        return "" if not isinstance(val, (dict, list)) else ([] if isinstance(val, list) else {})
    if isinstance(val, dict):
        return {k: normalize(v) for k, v in val.items()}
    if isinstance(val, list):
        return [normalize(x) for x in val]
    return val


def load_standard_cases():
    with open("src/test_data/azure_logic_apps_edi_as2_connections_data.json") as f:
        data = json.load(f)
    cases = []
    for entry in data:
        input_data = entry.get("input", {})
        output_data = entry.get("output", {})
        test_case_id = entry["test_case_id"]
        cases.append((input_data, output_data, test_case_id))
    return cases


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return AzureLogicAppsEDIAs2Handler(db)


@pytest.mark.parametrize(
    "case",
    load_standard_cases(),
    ids=[c[2] for c in load_standard_cases()],
)
def test_all_standard_cases(handler, case):
    input_data, expected_output, test_case_id = case
    partner = input_data.get("partner", "")
    protocol = input_data.get("protocol", "")
    document_types = input_data.get("document_types", [])
    document_types = ",".join(document_types) if isinstance(document_types, list) else document_types
    test_mode = input_data.get("test_mode")
    actual = handler.query_edi_as2_connection(partner, protocol, document_types, test_mode)
    assert actual is not None, f"No result for input: {input_data}"
    expected_output_filtered = {k: v for k, v in expected_output.items() if k not in ["test_results", "go_live_date"]}
    actual_filtered = {k: v for k, v in actual.dict().items() if k not in ["test_results", "go_live_date"]}
    assert normalize(actual_filtered) == normalize(expected_output_filtered), f"Mismatch: input={input_data}, \nExpected: {expected_output_filtered}\nActual: {actual_filtered}"
