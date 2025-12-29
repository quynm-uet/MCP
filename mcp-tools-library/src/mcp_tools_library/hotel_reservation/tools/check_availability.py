"""Check availability tool for Hotel Reservation MCP server."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Hotel, Availability


class CheckAvailabilityInput(BaseModel):
    """Input model for check_availability tool."""

    model_config = ConfigDict(extra="forbid")

    hotel_id: str = Field(
        ...,
        description="Unique identifier of the hotel.",
        examples=["HOTEL-001"]
    )
    check_in_date: str = Field(
        ...,
        description="Check-in date in YYYY-MM-DD format.",
        examples=["2024-03-15"]
    )
    check_out_date: str = Field(
        ...,
        description="Check-out date in YYYY-MM-DD format.",
        examples=["2024-03-18"]
    )
    guests: int = Field(
        ...,
        ge=1,
        description="Number of guests.",
        examples=[2]
    )
    room_type_id: Optional[str] = Field(
        None,
        description="Specific room type to check availability for (optional).",
        examples=["ROOM-001"]
    )


class AvailabilityInfo(BaseModel):
    """Availability information for a specific date."""

    model_config = ConfigDict(extra="forbid")

    hotel_id: str = Field(..., description="Identifier of the hotel.")
    room_type_id: str = Field(..., description="Identifier of the room type.")
    room_type_name: str = Field(..., description="Name of the room type.")
    date: str = Field(..., description="Date in YYYY-MM-DD format.")
    available_rooms: int = Field(..., description="Number of rooms available.")
    price_per_night: float = Field(..., description="Price per night for this date.")
    is_available: bool = Field(..., description="Whether rooms are available.")


class CheckAvailabilityOutput(BaseModel):
    """Output model for check_availability tool."""

    model_config = ConfigDict(extra="forbid")

    availability: List[AvailabilityInfo] = Field(
        ...,
        description="Availability information for each date in the requested range."
    )
    total_available_rooms: int = Field(
        ...,
        description="Minimum number of available rooms across all dates."
    )
    is_available: bool = Field(
        ...,
        description="Whether rooms are available for the entire requested period."
    )
    total_price: Optional[float] = Field(
        None,
        description="Total price for the entire stay if available."
    )


class CheckAvailabilityTool(Tool):
    """Tool for checking room availability at a hotel for specific dates."""

    @property
    def name(self) -> str:
        return "check_availability"

    @property
    def description(self) -> str:
        return (
            "Checks room availability for a specific hotel and date range. "
            "Use this function to verify if rooms are available at a specific hotel for "
            "the desired dates and number of guests. Optionally specify a particular room type "
            "to check availability for that specific type."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CheckAvailabilityInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CheckAvailabilityOutput

    def _generate_date_range(self, start_date: str, end_date: str) -> List[str]:
        """Generate a list of dates between start and end (exclusive of end)."""
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        dates = []
        current = start
        while current < end:
            dates.append(current.strftime("%Y-%m-%d"))
            current += timedelta(days=1)
        return dates

    async def run(self, db: InMemoryDatabase, request: CheckAvailabilityInput) -> CheckAvailabilityOutput:
        """Check room availability for the specified hotel and dates."""
        # Validate hotel exists
        hotel = db.get_by_id(Hotel, request.hotel_id)
        if hotel is None:
            raise Tool.ExecutionError(f"Hotel not found with ID: {request.hotel_id}")

        # Validate dates
        try:
            check_in = datetime.strptime(request.check_in_date, "%Y-%m-%d")
            check_out = datetime.strptime(request.check_out_date, "%Y-%m-%d")
        except ValueError:
            raise Tool.ExecutionError("Invalid date format. Use YYYY-MM-DD format.")

        if check_out <= check_in:
            raise Tool.ExecutionError("Check-out date must be after check-in date.")

        # Get room types to check
        room_types_to_check = []
        room_type_map: Dict[str, str] = {}  # room_type_id -> name

        if request.room_type_id:
            # Check specific room type
            room_type = next(
                (rt for rt in hotel.room_types if rt.room_type_id == request.room_type_id),
                None
            )
            if room_type is None:
                raise Tool.ExecutionError(
                    f"Room type '{request.room_type_id}' not found in hotel '{request.hotel_id}'"
                )
            if room_type.max_occupancy < request.guests:
                raise Tool.ExecutionError(
                    f"Room type '{room_type.name}' can only accommodate {room_type.max_occupancy} guests, "
                    f"but {request.guests} guests requested."
                )
            room_types_to_check.append(room_type)
            room_type_map[room_type.room_type_id] = room_type.name
        else:
            # Check all room types that can accommodate the guests
            for rt in hotel.room_types:
                if rt.max_occupancy >= request.guests:
                    room_types_to_check.append(rt)
                    room_type_map[rt.room_type_id] = rt.name

        if not room_types_to_check:
            raise Tool.ExecutionError(
                f"No room types available for {request.guests} guests at this hotel."
            )

        # Generate date range
        dates_to_check = self._generate_date_range(request.check_in_date, request.check_out_date)

        # Get all availability records
        all_availability = db.get_all(Availability)

        # Build availability info
        availability_list: List[AvailabilityInfo] = []
        room_type_availability: Dict[str, List[Availability]] = {
            rt.room_type_id: [] for rt in room_types_to_check
        }

        for avail in all_availability:
            if avail.hotel_id == request.hotel_id and avail.date in dates_to_check:
                if avail.room_type_id in room_type_map:
                    room_type_availability[avail.room_type_id].append(avail)
                    availability_list.append(AvailabilityInfo(
                        hotel_id=avail.hotel_id,
                        room_type_id=avail.room_type_id,
                        room_type_name=room_type_map[avail.room_type_id],
                        date=avail.date,
                        available_rooms=avail.available_rooms,
                        price_per_night=avail.price_per_night,
                        is_available=avail.is_available
                    ))

        # Sort availability by date and room type
        availability_list.sort(key=lambda x: (x.room_type_id, x.date))

        # Check if rooms are available for entire period for at least one room type
        is_fully_available = False
        total_price: Optional[float] = None
        min_available_rooms = 0

        for room_type_id, avails in room_type_availability.items():
            # Check if we have availability for all dates
            dates_covered = {a.date for a in avails}
            if dates_covered == set(dates_to_check):
                # Check if all dates have available rooms
                if all(a.is_available and a.available_rooms > 0 for a in avails):
                    is_fully_available = True
                    room_min = min(a.available_rooms for a in avails)
                    room_total = sum(a.price_per_night for a in avails)

                    if total_price is None or room_total < total_price:
                        total_price = room_total
                        min_available_rooms = room_min

        # If no availability records found, check room types' base prices
        if not availability_list:
            # No availability records - assume rooms are available based on base data
            for rt in room_types_to_check:
                for date in dates_to_check:
                    availability_list.append(AvailabilityInfo(
                        hotel_id=request.hotel_id,
                        room_type_id=rt.room_type_id,
                        room_type_name=rt.name,
                        date=date,
                        available_rooms=5,  # Default availability
                        price_per_night=rt.base_price,
                        is_available=True
                    ))
            is_fully_available = True
            min_available_rooms = 5
            total_price = sum(rt.base_price for rt in room_types_to_check[:1]) * len(dates_to_check)

        return CheckAvailabilityOutput(
            availability=availability_list,
            total_available_rooms=min_available_rooms,
            is_available=is_fully_available,
            total_price=total_price
        )

