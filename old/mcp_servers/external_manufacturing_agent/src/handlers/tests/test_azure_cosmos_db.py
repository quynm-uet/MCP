import json
import os

import pytest
from external_manufacturing_agent.src.database import ExternalManufacturingDatabase
from external_manufacturing_agent.src.handlers.azure_cosmos_db import (
    AzureCosmosDBQMSHandler,
)

# Load test data
DATA_PATH = os.path.join(os.path.dirname(__file__), "../../test_data/azure_cosmos_db_qms_data.json")
with open(DATA_PATH) as f:
    test_cases = json.load(f)


def normalize(val):
    # Helper to convert input to string or JSON string for handler
    if isinstance(val, list):
        return json.dumps(val)
    elif val is None:
        return ""
    return str(val)


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return AzureCosmosDBQMSHandler(db)


@pytest.mark.parametrize(
    "case",
    test_cases,
    ids=[c.get("test_case_id", "no_id") for c in test_cases],
)
def test_qms_case(handler, case):
    input_data = case.get("input", {})
    expected_output = case.get("output", None)
    part = normalize(input_data.get("part"))
    standard = normalize(input_data.get("standard"))
    scope = normalize(input_data.get("scope"))

    def parse_field(val):
        val = val.strip() if isinstance(val, str) else val
        if not val:
            return None
        try:
            parsed = json.loads(val)
            if isinstance(parsed, list):
                return parsed
            return val
        except Exception:
            return val

    parsed_part = parse_field(part)
    parsed_standard = parse_field(standard)
    parsed_scope = scope.strip() or None
    result = handler.check_qms_compliance(
        part=parsed_part,
        standard=parsed_standard,
        scope=parsed_scope,
    )
    expected_status = expected_output.get("compliance_status", False)
    expected_certificates = expected_output.get("certificates", [])
    assert result.compliance_status == expected_status, f"Failed for test_case_id={case.get('test_case_id')}"
    assert result.certificates == expected_certificates, f"Failed for test_case_id={case.get('test_case_id')}"
