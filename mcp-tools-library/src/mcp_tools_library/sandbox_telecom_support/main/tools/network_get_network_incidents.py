from typing import Optional, Type, List
from datetime import datetime, timedelta

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import NetworkIncident, NetworkStatus, ServiceType


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0)


class GetNetworkIncidentsInput(BaseModel):
    """Input model for retrieving network incidents."""

    model_config = ConfigDict(extra="forbid")

    zip_code: Optional[str] = Field(
        None,
        description="ZIP code to check for affected network incidents.",
        examples=["60601"],
    )

    city: Optional[str] = Field(
        None,
        description="City name to filter network incidents.",
        examples=["Chicago"],
    )

    affected_region: Optional[str] = Field(
        None,
        description="Service region affected by the incident.",
        examples=["Midwest Region"],
    )

    service_type: Optional[ServiceType] = Field(
        None,
        description="Service type affected by the incident.",
        examples=[ServiceType.mobile],
    )

    network_status: Optional[NetworkStatus] = Field(
        None,
        description="Network status of the incident.",
        examples=[NetworkStatus.degraded],
    )


class GetNetworkIncidentsOutput(BaseModel):
    """Output model for retrieving network incidents."""

    model_config = ConfigDict(extra="forbid")

    incidents: List[NetworkIncident] = Field(
        ...,
        description="List of matching network incidents."
    )


class GetNetworkIncidentsTool(Tool):
    """Retrieve active or recently resolved network incidents."""

    @property
    def name(self) -> str:
        return "network_get_network_incidents"

    @property
    def description(self) -> str:
        return (
            "Fetches network incident information from the network operations system, "
            "filtered by location (zip code, city, region) or service type. "
            "Returns incident details including status, affected areas, and description."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetNetworkIncidentsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetNetworkIncidentsOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetNetworkIncidentsInput,
    ) -> GetNetworkIncidentsOutput:

        now = FIXED_CURRENT_TIME
        incidents = db.get_all(NetworkIncident)

        def is_recent_or_active(incident: NetworkIncident) -> bool:
            if incident.resolved_at is None:
                return True
            return incident.resolved_at >= now - timedelta(hours=24)

        filtered = [
            i for i in incidents
            if is_recent_or_active(i)
        ]

        if request.zip_code:
            filtered = [
                i for i in filtered
                if request.zip_code in i.affected_zip_codes
            ]

        if request.city:
            filtered = [
                i for i in filtered
                if i.affected_city == request.city
            ]

        if request.affected_region:
            filtered = [
                i for i in filtered
                if i.affected_region == request.affected_region
            ]

        if request.service_type:
            filtered = [
                i for i in filtered
                if i.service_type == request.service_type
            ]

        if request.network_status:
            filtered = [
                i for i in filtered
                if i.network_status == request.network_status
            ]

        filtered.sort(
            key=lambda i: i.started_at,
            reverse=True,
        )

        return GetNetworkIncidentsOutput(incidents=filtered)
