from __future__ import annotations

from typing import Type, Optional
from datetime import datetime, timedelta, timezone
import math

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import WorkOrder, Vendor

# Fixed time for repeatability
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class GetVendorEtaInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    work_order_id: str = Field(..., description="Work order identifier", examples=["WO-00012345"])


class GetVendorEtaOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scheduled_date: Optional[datetime] = Field(None, description="Scheduled service date.")
    eta_hours: Optional[int] = Field(None, description="Estimated hours until arrival.")
    technician_name: Optional[str] = Field(None, description="Assigned technician name if available.")
    technician_phone: Optional[str] = Field(None, description="Technician contact number if available.")


class GetVendorEtaTool(Tool):
    @property
    def name(self) -> str:
        return "vendor_dispatch_api_get_vendor_eta"

    @property
    def description(self) -> str:
        return "Retrieves the estimated arrival time and technician information for an existing work order."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetVendorEtaInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetVendorEtaOutput

    async def run(self, db: InMemoryDatabase, request: GetVendorEtaInput) -> GetVendorEtaOutput:
        def _compute_eta_hours(created_date: datetime, sla_hours: int) -> int:
            now = FIXED_CURRENT_TIME
            arrival_dt = created_date + timedelta(hours=sla_hours)
            remaining_hours = (arrival_dt - now).total_seconds() / 3600.0
            return max(0, int(math.ceil(remaining_hours)))

        work_order = db.get_by_id(WorkOrder, request.work_order_id)
        if work_order is None:
            raise Tool.ExecutionError(f"Work order not found: work_order_id='{request.work_order_id}'")

        eta_hours: Optional[int] = None

        vendor_id = getattr(work_order, "vendor_id", None)
        created_date = getattr(work_order, "created_date", None)

        vendor = db.get_by_id(Vendor, vendor_id) if vendor_id else None
        if vendor is not None and created_date is not None:
            eta_hours = _compute_eta_hours(created_date, int(vendor.sla_response_hours))

        return GetVendorEtaOutput(
            scheduled_date=getattr(work_order, "scheduled_date", None),
            eta_hours=eta_hours,
            technician_name=getattr(work_order, "technician_name", None),
            technician_phone=getattr(work_order, "technician_phone", None),
        )
