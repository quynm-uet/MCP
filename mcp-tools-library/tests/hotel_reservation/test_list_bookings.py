"""Tests for list_bookings tool."""

import pytest
from mcp_tools_library.hotel_reservation.models import BookingStatus
from mcp_tools_library.hotel_reservation.tools.list_bookings import ListBookingsInput


@pytest.mark.anyio
async def test_list_bookings_for_user(list_bookings_tool, db):
    """Test listing bookings for a specific user."""
    request = ListBookingsInput(user_id="USER-001")
    result = await list_bookings_tool.run_with_validation(db, request)

    assert "bookings" in result
    assert "total_count" in result
    # USER-001 has 2 bookings in initial data
    assert result["total_count"] == 2


@pytest.mark.anyio
async def test_list_bookings_filter_by_status(list_bookings_tool, db):
    """Test filtering bookings by status."""
    request = ListBookingsInput(user_id="USER-001", status=BookingStatus.CONFIRMED)
    result = await list_bookings_tool.run_with_validation(db, request)

    for booking in result["bookings"]:
        assert booking["booking_status"] == "confirmed"


@pytest.mark.anyio
async def test_list_bookings_with_limit(list_bookings_tool, db):
    """Test limiting number of returned bookings."""
    request = ListBookingsInput(user_id="USER-001", limit=1)
    result = await list_bookings_tool.run_with_validation(db, request)

    assert len(result["bookings"]) == 1
    assert result["total_count"] == 2  # Total should still show all matches


@pytest.mark.anyio
async def test_list_bookings_no_results(list_bookings_tool, db):
    """Test when user has no bookings."""
    request = ListBookingsInput(user_id="USER-NONEXISTENT")
    result = await list_bookings_tool.run_with_validation(db, request)

    assert result["total_count"] == 0
    assert len(result["bookings"]) == 0


@pytest.mark.anyio
async def test_list_bookings_sorted_by_date(list_bookings_tool, db):
    """Test that bookings are sorted by created_at descending."""
    request = ListBookingsInput(user_id="USER-001")
    result = await list_bookings_tool.run_with_validation(db, request)

    if len(result["bookings"]) > 1:
        for i in range(len(result["bookings"]) - 1):
            # Most recent first
            assert result["bookings"][i]["created_at"] >= result["bookings"][i + 1]["created_at"]


@pytest.mark.anyio
async def test_list_bookings_contains_required_fields(list_bookings_tool, db):
    """Test that booking summaries contain all required fields."""
    request = ListBookingsInput(user_id="USER-001")
    result = await list_bookings_tool.run_with_validation(db, request)

    if result["bookings"]:
        booking = result["bookings"][0]
        assert "booking_id" in booking
        assert "hotel_id" in booking
        assert "room_type_id" in booking
        assert "check_in_date" in booking
        assert "check_out_date" in booking
        assert "number_of_guests" in booking
        assert "total_price" in booking
        assert "booking_status" in booking
        assert "created_at" in booking


@pytest.mark.anyio
async def test_list_bookings_different_users(list_bookings_tool, db):
    """Test that different users see different bookings."""
    result_user1 = await list_bookings_tool.run_with_validation(
        db, ListBookingsInput(user_id="USER-001")
    )
    result_user3 = await list_bookings_tool.run_with_validation(
        db, ListBookingsInput(user_id="USER-003")
    )

    # Different users should have different booking counts
    assert result_user1["total_count"] == 2  # USER-001 has 2 bookings
    assert result_user3["total_count"] == 1  # USER-003 has 1 booking


@pytest.mark.anyio
async def test_list_bookings_filter_pending(list_bookings_tool, db):
    """Test filtering for pending bookings."""
    request = ListBookingsInput(user_id="USER-001", status=BookingStatus.PENDING)
    result = await list_bookings_tool.run_with_validation(db, request)

    for booking in result["bookings"]:
        assert booking["booking_status"] == "pending"


@pytest.mark.anyio
async def test_list_bookings_filter_cancelled(list_bookings_tool, db):
    """Test filtering for cancelled bookings."""
    request = ListBookingsInput(user_id="USER-005", status=BookingStatus.CANCELLED)
    result = await list_bookings_tool.run_with_validation(db, request)

    # USER-005 has one cancelled booking
    assert result["total_count"] == 1
    assert result["bookings"][0]["booking_status"] == "cancelled"


def test_list_bookings_tool_properties(list_bookings_tool):
    """Test tool properties."""
    assert list_bookings_tool.name == "list_bookings"
    assert "booking" in list_bookings_tool.description.lower()

