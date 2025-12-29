"""Tests for check_availability tool."""

import pytest
from mcp_core import Tool
from mcp_tools_library.hotel_reservation.tools.check_availability import CheckAvailabilityInput


@pytest.mark.anyio
async def test_check_availability_success(check_availability_tool, db):
    """Test checking availability for a valid hotel and dates."""
    request = CheckAvailabilityInput(
        hotel_id="HOTEL-001",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guests=2
    )
    result = await check_availability_tool.run_with_validation(db, request)

    assert "availability" in result
    assert "is_available" in result
    assert "total_available_rooms" in result
    assert len(result["availability"]) > 0


@pytest.mark.anyio
async def test_check_availability_specific_room_type(check_availability_tool, db):
    """Test checking availability for a specific room type."""
    request = CheckAvailabilityInput(
        hotel_id="HOTEL-001",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guests=2,
        room_type_id="ROOM-001-STD"
    )
    result = await check_availability_tool.run_with_validation(db, request)

    assert "availability" in result
    # All availability records should be for the specified room type
    for avail in result["availability"]:
        assert avail["room_type_id"] == "ROOM-001-STD"


@pytest.mark.anyio
async def test_check_availability_hotel_not_found(check_availability_tool, db):
    """Test error when hotel doesn't exist."""
    request = CheckAvailabilityInput(
        hotel_id="NONEXISTENT",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guests=2
    )

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await check_availability_tool.run_with_validation(db, request)

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_check_availability_room_type_not_found(check_availability_tool, db):
    """Test error when room type doesn't exist."""
    request = CheckAvailabilityInput(
        hotel_id="HOTEL-001",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guests=2,
        room_type_id="INVALID-ROOM"
    )

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await check_availability_tool.run_with_validation(db, request)

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_check_availability_invalid_dates(check_availability_tool, db):
    """Test error when check-out is before check-in."""
    request = CheckAvailabilityInput(
        hotel_id="HOTEL-001",
        check_in_date="2025-03-17",
        check_out_date="2025-03-15",  # Before check-in
        guests=2
    )

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await check_availability_tool.run_with_validation(db, request)

    assert "check-out" in str(exc_info.value).lower() or "date" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_check_availability_too_many_guests(check_availability_tool, db):
    """Test error when guest count exceeds room capacity."""
    request = CheckAvailabilityInput(
        hotel_id="HOTEL-001",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guests=2,
        room_type_id="ROOM-001-STD"  # Standard room max 2 guests
    )

    # This should work
    result = await check_availability_tool.run_with_validation(db, request)
    assert "availability" in result

    # Now test with too many guests for standard room
    request_many = CheckAvailabilityInput(
        hotel_id="HOTEL-001",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guests=5,
        room_type_id="ROOM-001-STD"  # Max occupancy is 2
    )

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await check_availability_tool.run_with_validation(db, request_many)

    assert "accommodate" in str(exc_info.value).lower() or "guest" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_check_availability_includes_price(check_availability_tool, db):
    """Test that availability includes price information."""
    request = CheckAvailabilityInput(
        hotel_id="HOTEL-001",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guests=2
    )
    result = await check_availability_tool.run_with_validation(db, request)

    for avail in result["availability"]:
        assert "price_per_night" in avail
        assert avail["price_per_night"] > 0


@pytest.mark.anyio
async def test_check_availability_calculates_total_price(check_availability_tool, db):
    """Test that total price is calculated when available."""
    request = CheckAvailabilityInput(
        hotel_id="HOTEL-001",
        check_in_date="2025-03-15",
        check_out_date="2025-03-17",
        guests=2
    )
    result = await check_availability_tool.run_with_validation(db, request)

    if result["is_available"]:
        assert "total_price" in result
        assert result["total_price"] is not None


def test_check_availability_tool_properties(check_availability_tool):
    """Test tool properties."""
    assert check_availability_tool.name == "check_availability"
    assert "availability" in check_availability_tool.description.lower()

