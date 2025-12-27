from typing import Optional, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import CoverageArea, ServiceType


class GetCoverageInfoInput(BaseModel):
    """Input model for retrieving coverage information."""

    model_config = ConfigDict(extra="forbid")

    zip_code: str = Field(
        ...,
        description="ZIP or postal code to check coverage for.",
        examples=["60601"],
    )

    city: Optional[str] = Field(
        None,
        description="City name to refine coverage lookup.",
        examples=["Chicago"],
    )

    state: Optional[str] = Field(
        None,
        description="State code to refine coverage lookup.",
        examples=["IL"],
    )

    service_type: ServiceType = Field(
        ...,
        description="Service type to check coverage for.",
        examples=[ServiceType.home_internet],
    )


class GetCoverageInfoOutput(BaseModel):
    """Output model for retrieving coverage information."""

    model_config = ConfigDict(extra="forbid")

    coverage_info: Optional[CoverageArea] = Field(
        None,
        description="Coverage information for the requested location. Null if not available."
    )


class GetCoverageInfoTool(Tool):
    """Retrieve service coverage and availability information."""

    @property
    def name(self) -> str:
        return "network_get_coverage_info"

    @property
    def description(self) -> str:
        return (
            "Fetches coverage information from the network operations system for a specific address or location. "
            "Returns service availability status and coverage area classification for mobile and home internet services."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetCoverageInfoInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetCoverageInfoOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetCoverageInfoInput,
    ) -> GetCoverageInfoOutput:

        areas = [
            a for a in db.get_all(CoverageArea)
            if a.zip_code == request.zip_code
            and a.service_type == request.service_type
        ]

        if request.city:
            areas = [a for a in areas if a.city == request.city]

        if request.state:
            areas = [a for a in areas if a.state == request.state]

        if not areas:
            return GetCoverageInfoOutput(
                coverage_info=None
            )

        return GetCoverageInfoOutput(
            coverage_info=areas[0]
        )
