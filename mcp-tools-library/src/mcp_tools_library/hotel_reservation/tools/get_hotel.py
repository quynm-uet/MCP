"""Get hotel tool for Hotel Reservation MCP server."""

from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Hotel


class GetHotelInput(BaseModel):
    """Input model for get_hotel tool."""

    model_config = ConfigDict(extra="forbid")

    hotel_id: str = Field(
        ...,
        description="Unique identifier of the hotel to retrieve.",
        examples=["HOTEL-001"]
    )


class GetHotelOutput(BaseModel):
    """Output model for get_hotel tool."""

    model_config = ConfigDict(extra="forbid")

    hotel: Hotel = Field(
        ...,
        description="Detailed information about the requested hotel."
    )


class GetHotelTool(Tool):
    """Tool for retrieving detailed information about a specific hotel."""

    @property
    def name(self) -> str:
        return "get_hotel"

    @property
    def description(self) -> str:
        return (
            "Retrieves detailed information about a specific hotel by its ID. "
            "Use this function to get comprehensive details about a hotel including its amenities, "
            "room types, contact information, and location details."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetHotelInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetHotelOutput

    async def run(self, db: InMemoryDatabase, request: GetHotelInput) -> GetHotelOutput:
        """Retrieve detailed information about a specific hotel."""
        hotel = db.get_by_id(Hotel, request.hotel_id)

        if hotel is None:
            raise Tool.ExecutionError(f"Hotel not found with ID: {request.hotel_id}")

        return GetHotelOutput(hotel=hotel)

