"""Book hotel tool for Hotel Reservation MCP server."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import (
    Hotel,
    Availability,
    Booking,
    BookingStatus,
    Guest,
    GuestDetails,
    PaymentDetails,
    PaymentMethod,
    PaymentStatus,
)


class GuestInput(BaseModel):
    """Input model for guest information."""

    first_name: str = Field(..., description="Guest's first name.")
    last_name: str = Field(..., description="Guest's last name.")
    email: Optional[str] = Field(None, description="Guest's email address.")
    phone: Optional[str] = Field(None, description="Guest's phone number.")


class GuestDetailsInput(BaseModel):
    """Input model for guest details."""

    primary_guest: GuestInput = Field(..., description="Information about the primary guest.")
    additional_guests: Optional[List[GuestInput]] = Field(
        None,
        description="Information about additional guests."
    )


class PaymentDetailsInput(BaseModel):
    """Input model for payment details."""

    payment_method: PaymentMethod = Field(..., description="Method of payment used.")
    card_last_four: Optional[str] = Field(None, description="Last four digits of the payment card.")


class BookHotelInput(BaseModel):
    """Input model for book_hotel tool."""

    model_config = ConfigDict(extra="forbid")

    hotel_id: str = Field(
        ...,
        description="Unique identifier of the hotel to book.",
        examples=["HOTEL-001"]
    )
    room_type_id: str = Field(
        ...,
        description="Unique identifier of the room type to book.",
        examples=["ROOM-001"]
    )
    user_id: str = Field(
        ...,
        description="Unique identifier of the user making the booking.",
        examples=["USER-123"]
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
    guest_details: GuestDetailsInput = Field(
        ...,
        description="Information about the guest(s) staying."
    )
    payment_details: PaymentDetailsInput = Field(
        ...,
        description="Payment information for the booking."
    )
    special_requests: Optional[str] = Field(
        None,
        description="Special requests or notes for the hotel.",
        examples=["Late check-in requested"]
    )


class BookHotelOutput(BaseModel):
    """Output model for book_hotel tool."""

    model_config = ConfigDict(extra="forbid")

    booking: Booking = Field(
        ...,
        description="Details of the created booking reservation."
    )
    confirmation_number: str = Field(
        ...,
        description="Confirmation number for the booking."
    )


class BookHotelTool(Tool):
    """Tool for creating a hotel reservation."""

    # Prefix for new booking IDs
    NEW_BOOKING_PREFIX = "BOOK-2"

    @property
    def name(self) -> str:
        return "book_hotel"

    @property
    def description(self) -> str:
        return (
            "Creates a hotel reservation with guest details and payment information. "
            "Use this function to create a booking with guest details, payment information, "
            "and special requests. Ensure the hotel and room type are available for the requested "
            "dates before creating the booking."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return BookHotelInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return BookHotelOutput

    def _generate_booking_id(self, existing_bookings: List[Booking]) -> str:
        """Generate a deterministic booking ID."""
        count = 0
        existing_ids = {b.booking_id for b in existing_bookings}
        while True:
            new_id = f"{self.NEW_BOOKING_PREFIX}-{count:06d}"
            if new_id not in existing_ids:
                return new_id
            count += 1

    def _generate_transaction_id(self, booking_id: str) -> str:
        """Generate a transaction ID based on booking ID."""
        return f"TXN-{booking_id.replace('BOOK-', '')}"

    def _generate_confirmation_number(self, booking_id: str) -> str:
        """Generate a confirmation number based on booking ID."""
        return f"CONF-{booking_id.replace('BOOK-', '')}"

    def _calculate_nights(self, check_in: str, check_out: str) -> int:
        """Calculate number of nights between dates."""
        start = datetime.strptime(check_in, "%Y-%m-%d")
        end = datetime.strptime(check_out, "%Y-%m-%d")
        return (end - start).days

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

    async def run(self, db: InMemoryDatabase, request: BookHotelInput) -> BookHotelOutput:
        """Create a hotel booking."""
        # Validate hotel exists
        hotel = db.get_by_id(Hotel, request.hotel_id)
        if hotel is None:
            raise Tool.ExecutionError(f"Hotel not found with ID: {request.hotel_id}")

        # Validate room type exists
        room_type = next(
            (rt for rt in hotel.room_types if rt.room_type_id == request.room_type_id),
            None
        )
        if room_type is None:
            raise Tool.ExecutionError(
                f"Room type '{request.room_type_id}' not found in hotel '{request.hotel_id}'"
            )

        # Validate dates
        try:
            check_in = datetime.strptime(request.check_in_date, "%Y-%m-%d")
            check_out = datetime.strptime(request.check_out_date, "%Y-%m-%d")
        except ValueError:
            raise Tool.ExecutionError("Invalid date format. Use YYYY-MM-DD format.")

        if check_out <= check_in:
            raise Tool.ExecutionError("Check-out date must be after check-in date.")

        # Calculate number of guests
        num_guests = 1  # Primary guest
        additional_guests = request.guest_details.additional_guests or []
        num_guests += len(additional_guests)

        # Check room capacity
        if num_guests > room_type.max_occupancy:
            raise Tool.ExecutionError(
                f"Room type '{room_type.name}' can only accommodate {room_type.max_occupancy} guests, "
                f"but {num_guests} guests specified."
            )

        # Calculate total price
        dates_to_check = self._generate_date_range(request.check_in_date, request.check_out_date)
        num_nights = len(dates_to_check)

        # Check availability and calculate price
        all_availability = db.get_all(Availability)
        availability_map: Dict[str, Availability] = {}

        for avail in all_availability:
            if (avail.hotel_id == request.hotel_id and
                    avail.room_type_id == request.room_type_id and
                    avail.date in dates_to_check):
                availability_map[avail.date] = avail

        # Calculate total price from availability records or base price
        total_price = 0.0
        for date in dates_to_check:
            if date in availability_map:
                avail = availability_map[date]
                if not avail.is_available or avail.available_rooms < 1:
                    raise Tool.ExecutionError(
                        f"No rooms available for '{room_type.name}' on {date}."
                    )
                total_price += avail.price_per_night
            else:
                # Use base price if no availability record
                total_price += room_type.base_price

        # Generate booking ID
        existing_bookings = db.get_all(Booking)
        booking_id = self._generate_booking_id(existing_bookings)

        # Create guest details
        primary_guest = Guest(
            first_name=request.guest_details.primary_guest.first_name,
            last_name=request.guest_details.primary_guest.last_name,
            email=request.guest_details.primary_guest.email,
            phone=request.guest_details.primary_guest.phone,
            date_of_birth=None
        )

        additional_guest_list = []
        for guest_input in additional_guests:
            additional_guest_list.append(Guest(
                first_name=guest_input.first_name,
                last_name=guest_input.last_name,
                email=guest_input.email,
                phone=guest_input.phone,
                date_of_birth=None
            ))

        guest_details = GuestDetails(
            primary_guest=primary_guest,
            additional_guests=additional_guest_list
        )

        # Create payment details
        payment_details = PaymentDetails(
            payment_method=request.payment_details.payment_method,
            card_last_four=request.payment_details.card_last_four,
            payment_status=PaymentStatus.COMPLETED,
            transaction_id=self._generate_transaction_id(booking_id)
        )

        # Create booking
        created_at = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        booking = Booking(
            booking_id=booking_id,
            hotel_id=request.hotel_id,
            room_type_id=request.room_type_id,
            user_id=request.user_id,
            guest_details=guest_details,
            check_in_date=request.check_in_date,
            check_out_date=request.check_out_date,
            number_of_guests=num_guests,
            total_price=round(total_price, 2),
            booking_status=BookingStatus.CONFIRMED,
            payment_details=payment_details,
            special_requests=request.special_requests,
            created_at=created_at
        )

        # Save booking to database
        db.create(booking)

        # Update availability (reduce available rooms)
        for date in dates_to_check:
            if date in availability_map:
                avail = availability_map[date]
                avail.available_rooms -= 1
                if avail.available_rooms == 0:
                    avail.is_available = False
                db.update(avail)

        confirmation_number = self._generate_confirmation_number(booking_id)

        return BookHotelOutput(
            booking=booking,
            confirmation_number=confirmation_number
        )

