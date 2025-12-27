from typing import Type, List

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase

from ..models import Vendor, VendorServiceType, Region


class GetVendorsForServiceInput(BaseModel):
    """Input model for retrieving vendors by service type and region."""

    model_config = ConfigDict(extra="forbid")

    service_type: VendorServiceType = Field(
        ...,
        description="Service type required for the work.",
        examples=[VendorServiceType.ESPRESSO_SERVICE],
    )

    region: Region = Field(
        ...,
        description="Region where the service is required.",
        examples=[Region.NORTH_AMERICA],
    )


class GetVendorsForServiceOutput(BaseModel):
    """Output model containing matching vendors."""

    model_config = ConfigDict(extra="forbid")

    vendors: List[Vendor] = Field(
        ...,
        description=(
            "List of active vendors matching the requested service type and region, "
            "sorted by SLA response time in ascending order."
        ),
    )


class GetVendorsForServiceTool(Tool):
    """Retrieve available vendors for a given service type and region."""

    @property
    def name(self) -> str:
        return "servicechannel_api_get_vendors_for_service"

    @property
    def description(self) -> str:
        return (
            "Retrieves list of contracted vendors available to provide a specific service type in a given region, with their SLA response times."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetVendorsForServiceInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetVendorsForServiceOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetVendorsForServiceInput,
    ) -> GetVendorsForServiceOutput:
        vendors = [
            v
            for v in db.get_all(Vendor)
            if v.is_active
            and v.service_type == request.service_type
            and v.region == request.region
        ]

        if not vendors:
            raise Tool.ExecutionError(
                "No active vendors found for the specified service type and region"
            )

        vendors_sorted = sorted(
            vendors,
            key=lambda v: v.sla_response_hours,
        )

        return GetVendorsForServiceOutput(vendors=vendors_sorted)
