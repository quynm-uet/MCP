from pydantic import BaseModel

from src.database import ExternalManufacturingDatabase


class ServiceNowRMAResponse(BaseModel):
    case_id: str
    case_type: str
    amount: int
    status: str
    requested_at: str
    reason: str
    refund_eta: str


class ServiceNowHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def process_servicenow_rma(
        self,
        order_id: str,
        case_type: str,
        case_id: str | None = None,
        items: list | None = None,
        reason: str | None = None,
        priority: str | None = None,
    ) -> ServiceNowRMAResponse:
        if case_id:
            query = """
            SELECT case_id, case_type, amount, status, requested_at, reason, refund_eta
            FROM servicenow_rma
            WHERE case_id = ?
            """
            params = [case_id]
        elif order_id and case_type:
            query = """
            SELECT case_id, case_type, amount, status, requested_at, reason, refund_eta
            FROM servicenow_rma
            WHERE related_order = ? AND case_type = ?
            """
            params = [order_id, case_type]
        elif order_id:
            query = """
            SELECT case_id, case_type, amount, status, requested_at, reason, refund_eta
            FROM servicenow_rma
            WHERE related_order = ?
            """
            params = [order_id]
        else:
            raise ValueError("Insufficient parameters to identify RMA case")
        result = self.database.execute(query, params).fetchone()
        if result:
            return ServiceNowRMAResponse(
                case_id=result["case_id"],
                case_type=result["case_type"],
                amount=result["amount"] or 1,
                status=result["status"],
                requested_at=result["requested_at"] or "",
                reason=result["reason"],
                refund_eta=result["refund_eta"] or "",
            )
        else:
            raise ValueError("No matching record found for the given parameters.")
