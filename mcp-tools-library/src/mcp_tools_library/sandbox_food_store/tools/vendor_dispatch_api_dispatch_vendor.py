from __future__ import annotations

from typing import Type, Optional
from datetime import datetime, timezone

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import (
    Account,
    Case,
    Vendor,
    Asset,
    WorkOrder,
    VendorServiceType,
    WorkOrderPriority,
    WorkOrderStatus,
    WorkOrderType,
    WorkOrderApproval,
)

# Fixed time for repeatability
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class DispatchVendorInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(..., description="Store number", examples=["STR-00001234"])
    store_id: str = Field(..., description="Store identifier", examples=["001Xx000003ABC1"])
    vendor_id: str = Field(..., description="Vendor identifier", examples=["VND-00012345"])
    case_id: str = Field(..., description="Case identifier", examples=["500Xx000004ABC1"])
    asset_id: Optional[str] = Field(None, description="Asset identifier", examples=["AST-00012345"])
    service_type: VendorServiceType = Field(..., description="Vendor service type", examples=["espresso_service"])
    priority: WorkOrderPriority = Field(..., description="Work order priority", examples=["Urgent"])
    problem_description: str = Field(
        ...,
        description="Problem description",
        examples=["E3 error on Mastrena - grinder blockage suspected"],
    )


class DispatchVendorOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    work_order_id: str = Field(
        ...,
        description="Generated work order ID in format WO-########.",
    )
    scheduled_date: Optional[datetime] = Field(
        None,
        description="Scheduled service date if available.",
    )
    eta_hours: int = Field(
        ...,
        description="Estimated hours until technician arrival.",
    )


class DispatchVendorTool(Tool):
    @property
    def name(self) -> str:
        return "vendor_dispatch_api_dispatch_vendor"

    @property
    def description(self) -> str:
        return (
            "Dispatches a vendor for equipment service, creating a work order and notifying the vendor. "
            "Returns the work order ID and estimated arrival."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return DispatchVendorInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return DispatchVendorOutput

    async def run(self, db: InMemoryDatabase, request: DispatchVendorInput) -> DispatchVendorOutput:
        if not request.store_number or not request.store_id or not request.vendor_id or not request.case_id:
            raise Tool.ExecutionError("Missing required parameters.")

        account = next((a for a in db.get_all(Account) if a.account_number == request.store_number), None)
        if account is None:
            raise Tool.ExecutionError("Store, vendor, or asset not found.")

        store_account = db.get_by_id(Account, request.store_id)
        if store_account is None:
            raise Tool.ExecutionError("Store, vendor, or asset not found.")

        case = db.get_by_id(Case, request.case_id)
        if case is None:
            raise Tool.ExecutionError("Store, vendor, or asset not found.")

        vendor = db.get_by_id(Vendor, request.vendor_id)
        if vendor is None:
            raise Tool.ExecutionError("Store, vendor, or asset not found.")

        if request.asset_id is not None:
            asset = db.get_by_id(Asset, request.asset_id)
            if asset is None:
                raise Tool.ExecutionError("Store, vendor, or asset not found.")

        eta_hours = int(vendor.sla_response_hours)

        existing_work_orders = db.get_all(WorkOrder)
        existing_ids = {wo.id for wo in existing_work_orders}
        count = 0
        while True:
            new_id = f"WO-{count:08d}"
            if new_id not in existing_ids:
                break
            count += 1

        work_order = WorkOrder(
            id=new_id,
            name=f"Vendor Dispatch - {request.service_type.value}",
            case_id=request.case_id,
            store_id=request.store_id,
            store_number=request.store_number,
            asset_id=request.asset_id,
            vendor_id=request.vendor_id,
            status=WorkOrderStatus.DISPATCHED,
            priority=request.priority,
            work_type=WorkOrderType.REPAIR,
            approval_status=WorkOrderApproval.NOT_REQUIRED,
            created_date=FIXED_CURRENT_TIME,
            scheduled_date=None,
            completed_date=None,
            estimated_cost=None,
            actual_cost=None,
            approved_by_id=None,
        )
        db.create(work_order)

        return DispatchVendorOutput(
            work_order_id=work_order.id,
            scheduled_date=work_order.scheduled_date,
            eta_hours=eta_hours,
        )
