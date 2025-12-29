"""Tests for get_hotel tool."""

import pytest
from mcp_core import Tool
from mcp_tools_library.hotel_reservation.tools.get_hotel import GetHotelInput


@pytest.mark.anyio
async def test_get_hotel_success(get_hotel_tool, db):
    """Test retrieving a hotel by ID."""
    request = GetHotelInput(hotel_id="HOTEL-001")
    result = await get_hotel_tool.run_with_validation(db, request)

    assert "hotel" in result
    hotel = result["hotel"]
    assert hotel["hotel_id"] == "HOTEL-001"
    assert hotel["name"] == "Grand Plaza Hotel"
    assert hotel["star_rating"] == 5


@pytest.mark.anyio
async def test_get_hotel_with_full_details(get_hotel_tool, db):
    """Test that hotel includes all expected fields."""
    request = GetHotelInput(hotel_id="HOTEL-001")
    result = await get_hotel_tool.run_with_validation(db, request)

    hotel = result["hotel"]
    # Check all required fields are present
    assert "hotel_id" in hotel
    assert "name" in hotel
    assert "description" in hotel
    assert "address" in hotel
    assert "star_rating" in hotel
    assert "amenities" in hotel
    assert "room_types" in hotel
    assert "contact_info" in hotel

    # Check nested address fields
    assert "city" in hotel["address"]
    assert "country" in hotel["address"]

    # Check room types
    assert len(hotel["room_types"]) > 0
    for room_type in hotel["room_types"]:
        assert "room_type_id" in room_type
        assert "name" in room_type
        assert "base_price" in room_type
        assert "max_occupancy" in room_type


@pytest.mark.anyio
async def test_get_hotel_not_found(get_hotel_tool, db):
    """Test error when hotel ID doesn't exist."""
    request = GetHotelInput(hotel_id="NONEXISTENT-001")

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await get_hotel_tool.run_with_validation(db, request)

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_different_hotels(get_hotel_tool, db):
    """Test retrieving different hotels."""
    # Get Grand Plaza Hotel
    result1 = await get_hotel_tool.run_with_validation(db, GetHotelInput(hotel_id="HOTEL-001"))
    assert result1["hotel"]["name"] == "Grand Plaza Hotel"

    # Get Seaside Resort
    result2 = await get_hotel_tool.run_with_validation(db, GetHotelInput(hotel_id="HOTEL-002"))
    assert result2["hotel"]["name"] == "Seaside Resort & Spa"

    # Get Paris hotel
    result3 = await get_hotel_tool.run_with_validation(db, GetHotelInput(hotel_id="HOTEL-005"))
    assert result3["hotel"]["name"] == "Le Petit Paris Hotel"


def test_get_hotel_tool_properties(get_hotel_tool):
    """Test tool properties."""
    assert get_hotel_tool.name == "get_hotel"
    assert "detail" in get_hotel_tool.description.lower()

