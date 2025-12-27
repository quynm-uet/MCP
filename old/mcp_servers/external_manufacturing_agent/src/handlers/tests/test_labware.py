import json
import os

import pytest
from external_manufacturing_agent.src.database import ExternalManufacturingDatabase
from external_manufacturing_agent.src.handlers.labware import (
    LabwareLIMSCertificatesHandler,
    replace_none_with_empty_str,
)

DATA_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "..",
        "test_data",
        "labware_lims_certificates_data.json",
    )
)
with open(DATA_PATH) as f:
    test_cases = json.load(f)


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return LabwareLIMSCertificatesHandler(db)


def normalize_input(val, default):
    return val if val is not None else default


@pytest.mark.parametrize(
    "case",
    test_cases,
    ids=[c.get("test_case_id", "no_id") for c in test_cases],
)
def test_all_labware_lims_certificates(handler, case):
    input_data = case.get("input", {})
    expected_output = case.get("output", None)
    lot_number = normalize_input(input_data.get("lot_number", ""), "")
    material_code = normalize_input(input_data.get("material_code", ""), "")
    test_standards = input_data.get("test_standards", []) or []
    date_range = input_data.get("date_range", {}) or {}
    date_range_from = date_range.get("from", "") if date_range else ""
    date_range_to = date_range.get("to", "") if date_range else ""
    include_raw_data = int(input_data.get("include_raw_data", False))
    part_number = input_data.get("part_number", "") or ""
    expected_output_clean = replace_none_with_empty_str(expected_output)
    result = handler.get_lims_certificate(
        lot_number=lot_number,
        material_code=material_code,
        test_standards=test_standards,
        date_range_from=date_range_from,
        date_range_to=date_range_to,
        include_raw_data=include_raw_data,
        part_number=part_number,
    )
    assert result.dict() == expected_output_clean, f"Failed for test_case_id={case.get('test_case_id')}"
