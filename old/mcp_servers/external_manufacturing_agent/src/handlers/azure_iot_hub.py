import json
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel

from src.database import ExternalManufacturingDatabase


class RealTimeProductionProgressResponse(BaseModel):
    order_id: str
    routing_step: str
    operation: str
    progress_percentage: float
    cycle_time_actual: float
    cycle_time_standard: float
    estimated_completion: str
    bottlenecks: list[dict]
    oee_metrics: dict = {}


class AzureIoTHubHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def get_real_time_production_progress(
        self,
        order_id: str,
        plant: Literal["Michigan", "Texas", "California", "Mexico"] | None = None,
        include_oee: bool = False,
        work_center: str | None = None,
    ) -> RealTimeProductionProgressResponse:
        query = "SELECT * FROM azure_iot_hub_production_progress WHERE order_id = ?"
        params = [order_id]

        if work_center:
            query += " AND work_center = ?"
            params.append(work_center)
        if plant:
            query += " AND plant = ?"
            params.append(plant)

        production_progress = self.database.fetch_one(query, params)

        if not production_progress:
            raise HTTPException(status_code=404, detail=f"Order {order_id} not found")

        response_data = RealTimeProductionProgressResponse(
            order_id=production_progress["order_id"],
            routing_step=production_progress["routing_step"],
            operation=production_progress["operation"],
            progress_percentage=production_progress["progress_percentage"],
            cycle_time_actual=production_progress["cycle_time_actual"] or 0,
            cycle_time_standard=production_progress["cycle_time_standard"] or 0,
            estimated_completion=production_progress["estimated_completion"] or "",
            bottlenecks=json.loads(production_progress["bottlenecks"]) if production_progress["bottlenecks"] else [],
        )

        if include_oee:
            response_data.oee_metrics = json.loads(production_progress["oee_metrics"]) if production_progress["oee_metrics"] else {}

        return response_data
