"""Tests for book_hotel tool."""

import pytest
from mcp_core import Tool
from mcp_tools_library.hotel_reservation.models import Booking, PaymentMethod
from mcp_tools_library.hotel_reservation.tools.book_hotel import BookHotelInput, GuestDetailsInput, GuestInput, PaymentDetailsInput


def make_guest_details(first_name: str = "Test", last_name: str = "User", email: str = "test@email.com"):
    """Create guest details for testing."""
    return GuestDetailsInput(
        primary_guest=GuestInput(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone="+1-555-123-4567"
        ),
        additional_guests=None
    )


def make_payment_details(method: PaymentMethod = PaymentMethod.CREDIT_CARD):
    """Create payment details for testing."""
    return PaymentDetailsInput(
        payment_method=method,
        card_last_four="1234"
    )


@pytest.mark.anyio
async def test_book_hotel_success(book_hotel_tool, db):
    """Test successful hotel booking."""
    request = BookHotelInput(
        hotel_id="HOTEL-001",
        room_type_id="ROOM-001-STD",
        user_id="USER-TEST-001",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guest_details=make_guest_details(),
        payment_details=make_payment_details(),
        special_requests="Early check-in if possible"
    )
    result = await book_hotel_tool.run_with_validation(db, request)

    assert "booking" in result
    assert "confirmation_number" in result
    booking = result["booking"]
    assert booking["hotel_id"] == "HOTEL-001"
    assert booking["room_type_id"] == "ROOM-001-STD"
    assert booking["user_id"] == "USER-TEST-001"
    assert booking["booking_status"] == "confirmed"
    assert booking["number_of_guests"] == 1


@pytest.mark.anyio
async def test_book_hotel_with_additional_guests(book_hotel_tool, db):
    """Test booking with additional guests."""
    request = BookHotelInput(
        hotel_id="HOTEL-001",
        room_type_id="ROOM-001-DLX",  # Deluxe room - max 3 guests
        user_id="USER-TEST-002",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guest_details=GuestDetailsInput(
            primary_guest=GuestInput(
                first_name="John",
                last_name="Doe",
                email="john@email.com"
            ),
            additional_guests=[
                GuestInput(first_name="Jane", last_name="Doe", email="jane@email.com"),
            ]
        ),
        payment_details=make_payment_details()
    )
    result = await book_hotel_tool.run_with_validation(db, request)

    booking = result["booking"]
    assert booking["number_of_guests"] == 2


@pytest.mark.anyio
async def test_book_hotel_updates_availability(book_hotel_tool, db):
    """Test that booking reduces available rooms."""
    from mcp_tools_library.hotel_reservation.models import Availability

    # Get initial availability
    initial_avail = [a for a in db.get_all(Availability)
                     if a.hotel_id == "HOTEL-001" and a.room_type_id == "ROOM-001-STD" and a.date == "2025-03-15"]
    initial_count = initial_avail[0].available_rooms if initial_avail else 0

    # Make booking
    request = BookHotelInput(
        hotel_id="HOTEL-001",
        room_type_id="ROOM-001-STD",
        user_id="USER-TEST-003",
        check_in_date="2025-03-15",
        check_out_date="2025-03-16",
        guest_details=make_guest_details(),
        payment_details=make_payment_details()
    )
    await book_hotel_tool.run_with_validation(db, request)

    # Check availability reduced
    updated_avail = [a for a in db.get_all(Availability)
                     if a.hotel_id == "HOTEL-001" and a.room_type_id == "ROOM-001-STD" and a.date == "2025-03-15"]
    if initial_avail and updated_avail:
        assert updated_avail[0].available_rooms == initial_count - 1


@pytest.mark.anyio
async def test_book_hotel_creates_in_database(book_hotel_tool, db):
    """Test that booking is saved to database."""
    initial_bookings = len(db.get_all(Booking))

    request = BookHotelInput(
        hotel_id="HOTEL-002",
        room_type_id="ROOM-002-GAR",
        user_id="USER-TEST-004",
        check_in_date="2025-04-01",
        check_out_date="2025-04-03",
        guest_details=make_guest_details(),
        payment_details=make_payment_details()
    )
    result = await book_hotel_tool.run_with_validation(db, request)

    # Check booking exists in database
    final_bookings = len(db.get_all(Booking))
    assert final_bookings == initial_bookings + 1

    # Verify the booking can be retrieved
    booking_id = result["booking"]["booking_id"]
    saved_booking = db.get_by_id(Booking, booking_id)
    assert saved_booking is not None


@pytest.mark.anyio
async def test_book_hotel_hotel_not_found(book_hotel_tool, db):
    """Test error when hotel doesn't exist."""
    request = BookHotelInput(
        hotel_id="NONEXISTENT",
        room_type_id="ROOM-001-STD",
        user_id="USER-TEST",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guest_details=make_guest_details(),
        payment_details=make_payment_details()
    )

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await book_hotel_tool.run_with_validation(db, request)

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_book_hotel_room_type_not_found(book_hotel_tool, db):
    """Test error when room type doesn't exist."""
    request = BookHotelInput(
        hotel_id="HOTEL-001",
        room_type_id="INVALID-ROOM",
        user_id="USER-TEST",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guest_details=make_guest_details(),
        payment_details=make_payment_details()
    )

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await book_hotel_tool.run_with_validation(db, request)

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_book_hotel_invalid_dates(book_hotel_tool, db):
    """Test error when check-out is before check-in."""
    request = BookHotelInput(
        hotel_id="HOTEL-001",
        room_type_id="ROOM-001-STD",
        user_id="USER-TEST",
        check_in_date="2025-03-17",
        check_out_date="2025-03-15",  # Before check-in
        guest_details=make_guest_details(),
        payment_details=make_payment_details()
    )

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await book_hotel_tool.run_with_validation(db, request)

    assert "date" in str(exc_info.value).lower() or "check" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_book_hotel_exceeds_capacity(book_hotel_tool, db):
    """Test error when guests exceed room capacity."""
    request = BookHotelInput(
        hotel_id="HOTEL-001",
        room_type_id="ROOM-001-STD",  # Max 2 guests
        user_id="USER-TEST",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guest_details=GuestDetailsInput(
            primary_guest=GuestInput(first_name="A", last_name="B", email="a@b.com"),
            additional_guests=[
                GuestInput(first_name="C", last_name="D", email="c@d.com"),
                GuestInput(first_name="E", last_name="F", email="e@f.com"),  # 3rd guest exceeds max
            ]
        ),
        payment_details=make_payment_details()
    )

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await book_hotel_tool.run_with_validation(db, request)

    assert "accommodate" in str(exc_info.value).lower() or "guest" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_book_hotel_generates_unique_ids(book_hotel_tool, db):
    """Test that each booking gets a unique ID."""
    request1 = BookHotelInput(
        hotel_id="HOTEL-001",
        room_type_id="ROOM-001-STD",
        user_id="USER-TEST-A",
        check_in_date="2025-04-10",
        check_out_date="2025-04-11",
        guest_details=make_guest_details(),
        payment_details=make_payment_details()
    )
    result1 = await book_hotel_tool.run_with_validation(db, request1)

    request2 = BookHotelInput(
        hotel_id="HOTEL-002",
        room_type_id="ROOM-002-GAR",
        user_id="USER-TEST-B",
        check_in_date="2025-04-10",
        check_out_date="2025-04-11",
        guest_details=make_guest_details(),
        payment_details=make_payment_details()
    )
    result2 = await book_hotel_tool.run_with_validation(db, request2)

    assert result1["booking"]["booking_id"] != result2["booking"]["booking_id"]
    assert result1["confirmation_number"] != result2["confirmation_number"]


def test_book_hotel_tool_properties(book_hotel_tool):
    """Test tool properties."""
    assert book_hotel_tool.name == "book_hotel"
    assert "reservation" in book_hotel_tool.description.lower() or "booking" in book_hotel_tool.description.lower()

