import json
import logging

from fastapi import HTTPException
from pydantic import BaseModel

from src.database import ExternalManufacturingDatabase

logger = logging.getLogger(__name__)


class FinancePaymentResult(BaseModel):
    payment_status: str
    payment_method: str
    failure_reason: str = ""
    last_attempt_date: str


class FinancePaymentsHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.db = database

    def query_finance_payment(self, order_id: str, customer_id: str = "") -> FinancePaymentResult:
        customer_id = customer_id or ""
        if customer_id:
            rows = self.db.fetch_all(
                """
                SELECT * FROM finance_payments_cases
                WHERE order_id = ? AND customer_id = ?
                """,
                (order_id, customer_id),
            )
        else:
            rows = self.db.fetch_all(
                """
                SELECT * FROM finance_payments_cases
                WHERE order_id = ? AND (customer_id IS NULL OR customer_id = "")
                """,
                (order_id,),
            )
        logger.debug(f"Found {len(rows)} candidate cases for order_id={order_id}, customer_id={customer_id}")
        for row in rows:
            output = json.loads(row[4])
            logger.info(f"Matched test case {row[0]} for order_id={order_id}, customer_id={customer_id}")
            if not output.get("failure_reason"):
                output["failure_reason"] = ""
            return FinancePaymentResult(**output)
        logger.warning(f"No matching finance payment test case for order_id={order_id}, customer_id={customer_id}")
        raise HTTPException(status_code=404, detail="No matching finance payment test case found.")
