import json

from fastapi import HTTPException
from pydantic import BaseModel

from src.database import ExternalManufacturingDatabase


class OrderStatusResponse(BaseModel):
    order_id: str
    status: str
    creation_date: str
    items: list[dict]
    holds: list[dict]


class SAPHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def get_order_status(
        self,
        order_id: str,
        include_history: bool,
        include_holds: bool,
        plant_code: str = None,
    ) -> OrderStatusResponse:
        """
        Get the status of an order with optional history and holds information.

        Args:
            order_id: Order ID in the format PO-YYYY-NNNNN
            include_history: Boolean flag to include order history
            include_holds: Boolean flag to include order holds
            plant_code: Optional plant code

        Returns:
            OrderStatusResponse containing order status information
        """
        query = "SELECT * FROM sap_orders WHERE order_id = ?"
        params = [order_id]

        if plant_code:
            query += " AND plant_code = ?"
            params.append(plant_code)

        order_status = self.database.fetch_one(query, params)

        if not order_status:
            raise HTTPException(status_code=404, detail=f"Order {order_id} not found")

        items = json.loads(order_status["items"]) if order_status["items"] else []

        holds = []
        if include_holds:
            holds = self.database.fetch_all("SELECT * FROM sap_order_holds WHERE order_id = ?", [order_id])
            holds = [{"type": h[1], "reason": h[2], "resolution_eta": h[3]} for h in holds]

        return OrderStatusResponse(
            order_id=order_status["order_id"],
            status=order_status["status"],
            creation_date=order_status["creation_date"],
            items=items,
            holds=holds if holds else [],
        )
