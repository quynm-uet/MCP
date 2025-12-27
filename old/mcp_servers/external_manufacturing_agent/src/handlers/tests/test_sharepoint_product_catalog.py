import json
import os

import pytest
from external_manufacturing_agent.src.database import ExternalManufacturingDatabase
from external_manufacturing_agent.src.handlers.sharepoint import SharepointHandler

DATA_PATH = os.path.join(os.path.dirname(__file__), "../../test_data/sharepoint_product_catalog_data.json")
with open(DATA_PATH) as f:
    test_cases = json.load(f)


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return SharepointHandler(db)


def remove_none(d):
    if isinstance(d, dict):
        return {k: remove_none(v) for k, v in d.items() if v is not None}
    elif isinstance(d, list):
        return [remove_none(x) for x in d]
    else:
        return d


@pytest.mark.parametrize(
    "case",
    test_cases,
    ids=[c.get("test_case_id", "no_id") for c in test_cases],
)
def test_sharepoint_product_catalog_case(handler, case):
    input_data = case.get("input", {})
    expected_output = case.get("output", None)

    kwargs = {
        "query": input_data.get("query"),
        "model": input_data.get("model"),
        "type": input_data.get("type"),
        "material": input_data.get("material"),
        "base_part": input_data.get("base_part"),
    }

    result = handler.search_sharepoint_product_catalog(**kwargs)
    result_json = json.loads(result.json())
    if "results" in result_json:
        result_json["results"] = sorted(result_json["results"], key=lambda x: str(x.get("product_id", "")))
    if "results" in expected_output:
        expected_output["results"] = sorted(expected_output["results"], key=lambda x: str(x.get("product_id", "")))
    result_json = remove_none(result_json)
    expected_output = remove_none(expected_output)
    print(result_json)
    print(expected_output)
    assert result_json == expected_output
