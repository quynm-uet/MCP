from __future__ import annotations

from typing import Type

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Account, Vendor, VendorData, VendorServiceType, WorkOrderPriority


class GetRecommendedVendorInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(..., description="Store number", examples=["STR-00001234"])
    service_type: VendorServiceType = Field(..., description="Vendor service type", examples=["espresso_service"])
    priority: WorkOrderPriority = Field(..., description="Work order priority", examples=["Urgent"])


class GetRecommendedVendorOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    recommended_vendor: VendorData = Field(
        ...,
        description="Vendor record with id, name, service_type, contact_phone, emergency_phone, sla_response_hours.",
    )
    eta_hours: int = Field(
        ...,
        description="Estimated time to arrival based on vendor SLA and priority.",
    )


class GetRecommendedVendorTool(Tool):
    @property
    def name(self) -> str:
        return "vendor_dispatch_api_get_recommended_vendor"

    @property
    def description(self) -> str:
        return (
            "Analyzes available vendors and recommends the best vendor based on service type, "
            "SLA, store region, and current availability."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetRecommendedVendorInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetRecommendedVendorOutput

    async def run(self, db: InMemoryDatabase, request: GetRecommendedVendorInput) -> GetRecommendedVendorOutput:
        account = next(
            (
                a
                for a in db.get_all(Account)
                if a.account_number == request.store_number
                or getattr(a, "store_number", None) == request.store_number
            ),
            None,
        )
        if account is None:
            raise Tool.ExecutionError("No vendor available for service type in region.")

        store_region = account.region

        candidates = [
            v
            for v in db.get_all(Vendor)
            if v.service_type == request.service_type and v.region == store_region and v.is_active is True
        ]

        if request.priority == WorkOrderPriority.EMERGENCY:
            emergency_candidates = [v for v in candidates if v.emergency_phone]
            if emergency_candidates:
                candidates = emergency_candidates

        if not candidates:
            raise Tool.ExecutionError("No vendor available for service type in region.")

        candidates.sort(key=lambda v: v.sla_response_hours)
        best = candidates[0]

        eta_hours = int(best.sla_response_hours)

        return GetRecommendedVendorOutput(
            recommended_vendor=VendorData(
                id=best.id,
                name=best.name,
                service_type=best.service_type.value,
                contact_phone=best.contact_phone,
                emergency_phone=best.emergency_phone,
                sla_response_hours=best.sla_response_hours,
            ),
            eta_hours=eta_hours,
        )
