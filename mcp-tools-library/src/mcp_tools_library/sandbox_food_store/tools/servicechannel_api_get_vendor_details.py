from typing import Type

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase

from ..models import Vendor


class GetVendorDetailsInput(BaseModel):
    """Input model for retrieving vendor details."""

    model_config = ConfigDict(extra="forbid")

    vendor_id: str = Field(
        ...,
        description="Unique vendor identifier.",
        examples=["VND-00000001"],
    )


class GetVendorDetailsOutput(BaseModel):
    """Output model containing vendor details."""

    model_config = ConfigDict(extra="forbid")

    vendor_data: Vendor = Field(
        ...,
        description=(
            "Vendor record from vendors table including id, name, service_type, region, contact_phone, emergency_phone, sla_response_hours, is_active."
        ),
    )


class GetVendorDetailsTool(Tool):
    """Retrieve detailed information about a specific vendor."""

    @property
    def name(self) -> str:
        return "servicechannel_api_get_vendor_details"

    @property
    def description(self) -> str:
        return (
            "Retrieves detailed information about a specific vendor including contact information, service types, regions covered, and SLA response times."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetVendorDetailsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetVendorDetailsOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetVendorDetailsInput,
    ) -> GetVendorDetailsOutput:
        vendor = db.get_by_id(Vendor, request.vendor_id)

        if vendor is None:
            raise Tool.ExecutionError(
                f"Vendor with id '{request.vendor_id}' not found"
            )

        return GetVendorDetailsOutput(vendor_data=vendor)
