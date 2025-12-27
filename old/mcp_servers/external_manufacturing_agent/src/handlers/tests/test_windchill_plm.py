import json

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.windchill import WindchillHandler

with open("src/test_data/windchill_plm_recommendations_data.json") as f:
    TEST_CASES = json.load(f)


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return WindchillHandler(db)


def normalize_spec(spec):
    return {
        "part_number": spec.get("part_number"),
        "revision": spec.get("revision"),
        "description": spec.get("description"),
        "specifications": spec.get("specifications"),
        "documents": spec.get("documents"),
        "compliance": spec.get("compliance"),
    }


def sort_specs(specs):
    return sorted(specs, key=lambda s: (s.get("part_number", ""), s.get("revision", "")))


@pytest.mark.parametrize(
    "case",
    TEST_CASES,
    ids=[c.get("test_case_id", "no_id") for c in TEST_CASES],
)
def test_windchill_plm_recommendations(handler, case):
    input_data = case["input"]
    expected_output = case["output"]
    response = handler.get_plm_recommendations(**input_data)
    actual = response.model_dump()
    assert sort_specs(actual["specifications"]) == sort_specs(expected_output["specifications"])
