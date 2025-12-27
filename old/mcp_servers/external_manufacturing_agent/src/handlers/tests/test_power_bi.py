import json
import os

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.power_bi import PowerBIReportHandler


def load_test_cases():
    path = os.path.join(os.path.dirname(__file__), "../../test_data/power_bi_reports_data.json")
    with open(path) as f:
        data = json.load(f)
    cases = []
    for entry in data:
        input_data = entry["input"]
        if isinstance(input_data, str):
            input_data = json.loads(input_data)
        expected = entry["output"]
        test_case_id = entry.get("test_case_id", None)
        cases.append((input_data, expected, test_case_id))
    return cases


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return PowerBIReportHandler(db)


@pytest.mark.parametrize(
    "input_data,expected,test_case_id",
    load_test_cases(),
    ids=[c[2] for c in load_test_cases()],
)
def test_generate_powerbi_report(handler, input_data, expected, test_case_id):
    metrics = input_data.get("metrics", [])
    if isinstance(metrics, str):
        try:
            metrics = json.loads(metrics)
        except Exception:
            metrics = [metrics]
    req = {
        "report_type": input_data.get("report_type", ""),
        "period": input_data.get("period", ""),
        "metrics": metrics,
        "format": input_data.get("format", ""),
        "data": input_data.get("data", ""),
        "partner_id": input_data.get("partner_id", ""),
        "dashboard_access_url": input_data.get("dashboard_access_url", ""),
    }
    result = handler.generate_powerbi_report(**req)
    for key in ["report_id", "url", "file_size", "expiration", "insights"]:
        assert getattr(result, key) == (expected.get(key, "") if expected else ({} if key == "insights" else ""))
