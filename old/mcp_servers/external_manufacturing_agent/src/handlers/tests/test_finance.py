import json

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.finance import FinancePaymentResult, FinancePaymentsHandler

with open("src/test_data/finance_payments_data.json") as f:
    TEST_CASES = json.load(f)


def normalize_output(output):
    if isinstance(output, str):
        output = json.loads(output)
    return {
        "payment_status": output.get("payment_status", ""),
        "payment_method": output.get("payment_method", ""),
        "failure_reason": output.get("failure_reason", "") or "",
        "last_attempt_date": output.get("last_attempt_date", ""),
    }


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return FinancePaymentsHandler(db)


@pytest.mark.parametrize(
    "case",
    TEST_CASES,
    ids=[c.get("test_case_id", "no_id") for c in TEST_CASES],
)
def test_query_finance_payment(handler, case):
    input_data = case["input"]
    if isinstance(input_data, str):
        input_data = json.loads(input_data)
    expected = normalize_output(case["output"])
    order_id = input_data.get("order_id", "")
    customer_id = input_data.get("customer_id", None)
    result = handler.query_finance_payment(
        order_id=order_id,
        customer_id=customer_id,
    )
    assert isinstance(result, FinancePaymentResult)
    assert result.dict() == expected
