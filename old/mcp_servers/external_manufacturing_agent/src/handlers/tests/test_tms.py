import json

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.tms import SAPHandler, ShipmentTrackingResponse


def normalize_output(output):
    def norm(val, default=None):
        return val if val is not None else default

    return {
        "tracking_number": norm(output.get("tracking_number"), None),
        "carrier": output.get("carrier", None),
        "status": norm(output.get("status"), None),
        "current_location": output.get("current_location", None),
        "eta": norm(output.get("eta"), None),
        "actual_delivery": norm(output.get("actual_delivery"), ""),
        "service_level": norm(output.get("service_level"), None),
        "dimensions": output.get("dimensions", None),
        "events": output.get("events", []),
        "pod": output.get("pod", None),
        "customs": output.get("customs", None),
    }


with open("src/test_data/tms_shipment_tracking_data.json") as f:
    TEST_CASES = json.load(f)


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return SAPHandler(db)


@pytest.mark.parametrize("case", TEST_CASES, ids=[c.get("test_case_id", "no_id") for c in TEST_CASES])
def test_get_shipment_tracking(handler, case):
    test_case_id = case.get("test_case_id", "")
    input_data = case["input"]
    output_data = case["output"]
    reference = input_data.get("reference", {})
    reference_type = reference.get("type", "order")
    reference_value = reference.get("value", "")
    carrier_code = input_data.get("carrier_code", None)
    include_pod = input_data.get("include_pod", False)
    include_customs = input_data.get("include_customs", False)
    expected = normalize_output(output_data)
    result = handler.get_shipment_tracking(
        reference_type=reference_type,
        reference_value=reference_value,
        carrier_code=carrier_code,
        include_pod=include_pod,
        include_customs=include_customs,
    )
    assert isinstance(result, ShipmentTrackingResponse)
    result_dict = result.model_dump()
    for key in expected:
        if expected[key] is None:
            continue
        if key in ("carrier", "current_location", "dimensions", "pod", "customs"):
            assert result_dict[key] == expected[key], f"Mismatch test_case_id {test_case_id} for {key}: {result_dict[key]} != {expected[key]}"
        elif key == "events":
            assert len(result_dict[key]) == len(expected[key]), f"Mismatch test_case_id {test_case_id} for events count: {len(result_dict[key])} != {len(expected[key])}"
        else:
            assert result_dict[key] == expected[key], f"Mismatch test_case_id {test_case_id} for {key}: {result_dict[key]} != {expected[key]}"
