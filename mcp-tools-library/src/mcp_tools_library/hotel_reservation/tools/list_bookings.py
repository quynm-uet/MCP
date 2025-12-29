"""List bookings tool for Hotel Reservation MCP server."""

from typing import List, Optional, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Booking, BookingStatus


class ListBookingsInput(BaseModel):
    """Input model for list_bookings tool."""

    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(
        ...,
        description="Unique identifier of the user whose bookings to retrieve.",
        examples=["USER-123"]
    )
    status: Optional[BookingStatus] = Field(
        None,
        description="Filter bookings by status (optional).",
        examples=["confirmed"]
    )
    limit: Optional[int] = Field(
        None,
        ge=1,
        le=100,
        description="Maximum number of bookings to return.",
        examples=[10]
    )


class BookingSummary(BaseModel):
    """Summary information about a booking."""

    model_config = ConfigDict(extra="forbid")

    booking_id: str = Field(..., description="Unique identifier for the booking.")
    hotel_id: str = Field(..., description="Identifier of the hotel.")
    room_type_id: str = Field(..., description="Identifier of the booked room type.")
    check_in_date: str = Field(..., description="Check-in date.")
    check_out_date: str = Field(..., description="Check-out date.")
    number_of_guests: int = Field(..., description="Number of guests.")
    total_price: float = Field(..., description="Total price for the stay.")
    booking_status: BookingStatus = Field(..., description="Current status of the booking.")
    created_at: str = Field(..., description="When the booking was created.")


class ListBookingsOutput(BaseModel):
    """Output model for list_bookings tool."""

    model_config = ConfigDict(extra="forbid")

    bookings: List[BookingSummary] = Field(
        ...,
        description="List of bookings for the specified user."
    )
    total_count: int = Field(
        ...,
        description="Total number of bookings for the user."
    )


class ListBookingsTool(Tool):
    """Tool for retrieving a user's booking history."""

    @property
    def name(self) -> str:
        return "list_bookings"

    @property
    def description(self) -> str:
        return (
            "Retrieves a list of bookings for a specific user. "
            "Use this function to retrieve all bookings for a specific user, optionally "
            "filtered by booking status. This is useful for users to see their booking history "
            "and current reservations."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return ListBookingsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ListBookingsOutput

    async def run(self, db: InMemoryDatabase, request: ListBookingsInput) -> ListBookingsOutput:
        """Retrieve bookings for a specific user."""
        all_bookings = db.get_all(Booking)

        # Filter by user_id
        user_bookings = [b for b in all_bookings if b.user_id == request.user_id]

        # Filter by status if provided
        if request.status:
            user_bookings = [b for b in user_bookings if b.booking_status == request.status]

        # Sort by created_at descending (most recent first)
        user_bookings.sort(key=lambda b: b.created_at, reverse=True)

        # Calculate total count before applying limit
        total_count = len(user_bookings)

        # Apply limit
        limit = request.limit or 10
        limited_bookings = user_bookings[:limit]

        # Convert to output format
        booking_summaries = []
        for booking in limited_bookings:
            booking_summaries.append(BookingSummary(
                booking_id=booking.booking_id,
                hotel_id=booking.hotel_id,
                room_type_id=booking.room_type_id,
                check_in_date=booking.check_in_date,
                check_out_date=booking.check_out_date,
                number_of_guests=booking.number_of_guests,
                total_price=booking.total_price,
                booking_status=booking.booking_status,
                created_at=booking.created_at
            ))

        return ListBookingsOutput(
            bookings=booking_summaries,
            total_count=total_count
        )

