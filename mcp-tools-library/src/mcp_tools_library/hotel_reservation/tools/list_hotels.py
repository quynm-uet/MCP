"""List hotels tool for Hotel Reservation MCP server."""

from typing import List, Optional, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Hotel


class ListHotelsInput(BaseModel):
    """Input model for list_hotels tool."""

    model_config = ConfigDict(extra="forbid")

    location: Optional[str] = Field(
        None,
        description="City, state, or country to search for hotels in.",
        examples=["New York", "Paris", "Miami Beach"]
    )
    check_in_date: Optional[str] = Field(
        None,
        description="Check-in date in YYYY-MM-DD format.",
        examples=["2024-03-15"]
    )
    check_out_date: Optional[str] = Field(
        None,
        description="Check-out date in YYYY-MM-DD format.",
        examples=["2024-03-18"]
    )
    guests: Optional[int] = Field(
        None,
        ge=1,
        description="Number of guests.",
        examples=[2]
    )
    min_star_rating: Optional[int] = Field(
        None,
        ge=1,
        le=5,
        description="Minimum star rating filter (1-5).",
        examples=[4]
    )
    max_price_per_night: Optional[float] = Field(
        None,
        gt=0,
        description="Maximum price per night filter.",
        examples=[200.0]
    )
    amenities: Optional[List[str]] = Field(
        None,
        description="List of required amenities.",
        examples=[["wifi", "pool", "gym"]]
    )
    limit: Optional[int] = Field(
        None,
        ge=1,
        le=100,
        description="Maximum number of hotels to return.",
        examples=[20]
    )


class HotelSummary(BaseModel):
    """Summary information about a hotel for list view."""

    model_config = ConfigDict(extra="forbid")

    hotel_id: str = Field(..., description="Unique identifier for the hotel.")
    name: str = Field(..., description="Name of the hotel.")
    description: str = Field(..., description="Detailed description of the hotel.")
    city: str = Field(..., description="City where the hotel is located.")
    country: str = Field(..., description="Country where the hotel is located.")
    star_rating: int = Field(..., description="Hotel star rating (1-5 stars).")
    amenities: List[str] = Field(..., description="List of hotel amenities.")
    min_price: float = Field(..., description="Minimum price per night across all room types.")


class ListHotelsOutput(BaseModel):
    """Output model for list_hotels tool."""

    model_config = ConfigDict(extra="forbid")

    hotels: List[HotelSummary] = Field(
        ...,
        description="List of hotels matching the search criteria."
    )
    total_count: int = Field(
        ...,
        description="Total number of hotels matching the criteria."
    )


class ListHotelsTool(Tool):
    """Tool for searching hotels based on location, dates, and filters."""

    @property
    def name(self) -> str:
        return "list_hotels"

    @property
    def description(self) -> str:
        return (
            "Retrieves a list of hotels based on search criteria including location, dates, and filters. "
            "Use this function to find available hotels that match the user's criteria including location, "
            "check-in/check-out dates, number of guests, star rating, price range, and required amenities. "
            "The function will return a list of hotels with their basic information."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return ListHotelsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ListHotelsOutput

    async def run(self, db: InMemoryDatabase, request: ListHotelsInput) -> ListHotelsOutput:
        """Search for hotels based on the provided criteria."""
        hotels = db.get_all(Hotel)
        filtered_hotels: List[Hotel] = []

        for hotel in hotels:
            # Filter by location (city, state, or country)
            if request.location:
                location_lower = request.location.lower()
                matches_location = (
                    location_lower in hotel.address.city.lower() or
                    location_lower in hotel.address.country.lower() or
                    (hotel.address.state and location_lower in hotel.address.state.lower())
                )
                if not matches_location:
                    continue

            # Filter by star rating
            if request.min_star_rating and hotel.star_rating < request.min_star_rating:
                continue

            # Filter by amenities
            if request.amenities:
                hotel_amenities_lower = [a.lower() for a in hotel.amenities]
                required_amenities_lower = [a.lower() for a in request.amenities]
                if not all(amenity in hotel_amenities_lower for amenity in required_amenities_lower):
                    continue

            # Filter by max price (check if any room type is within budget)
            if request.max_price_per_night:
                min_room_price = min(
                    (rt.base_price for rt in hotel.room_types),
                    default=float('inf')
                )
                if min_room_price > request.max_price_per_night:
                    continue

            # Filter by guest capacity (check if any room type can accommodate)
            if request.guests:
                max_occupancy = max(
                    (rt.max_occupancy for rt in hotel.room_types),
                    default=0
                )
                if max_occupancy < request.guests:
                    continue

            filtered_hotels.append(hotel)

        # Calculate total count before applying limit
        total_count = len(filtered_hotels)

        # Apply limit
        limit = request.limit or 20
        limited_hotels = filtered_hotels[:limit]

        # Convert to output format
        hotel_summaries = []
        for hotel in limited_hotels:
            min_price = min(
                (rt.base_price for rt in hotel.room_types),
                default=0.0
            )
            hotel_summaries.append(HotelSummary(
                hotel_id=hotel.hotel_id,
                name=hotel.name,
                description=hotel.description,
                city=hotel.address.city,
                country=hotel.address.country,
                star_rating=hotel.star_rating,
                amenities=hotel.amenities,
                min_price=min_price
            ))

        return ListHotelsOutput(
            hotels=hotel_summaries,
            total_count=total_count
        )

