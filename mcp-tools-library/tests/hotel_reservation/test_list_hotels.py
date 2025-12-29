"""Tests for list_hotels tool."""

import pytest
from mcp_tools_library.hotel_reservation.tools.list_hotels import ListHotelsInput


@pytest.mark.anyio
async def test_list_all_hotels(list_hotels_tool, db):
    """Test listing all hotels without filters."""
    request = ListHotelsInput()
    result = await list_hotels_tool.run_with_validation(db, request)

    assert "hotels" in result
    assert "total_count" in result
    assert result["total_count"] == 5
    assert len(result["hotels"]) == 5


@pytest.mark.anyio
async def test_list_hotels_by_location_city(list_hotels_tool, db):
    """Test filtering hotels by city."""
    request = ListHotelsInput(location="New York")
    result = await list_hotels_tool.run_with_validation(db, request)

    assert result["total_count"] == 1
    assert len(result["hotels"]) == 1
    assert result["hotels"][0]["city"] == "New York"


@pytest.mark.anyio
async def test_list_hotels_by_location_country(list_hotels_tool, db):
    """Test filtering hotels by country."""
    request = ListHotelsInput(location="France")
    result = await list_hotels_tool.run_with_validation(db, request)

    assert result["total_count"] == 1
    assert len(result["hotels"]) == 1
    assert result["hotels"][0]["country"] == "France"


@pytest.mark.anyio
async def test_list_hotels_by_star_rating(list_hotels_tool, db):
    """Test filtering hotels by minimum star rating."""
    request = ListHotelsInput(min_star_rating=5)
    result = await list_hotels_tool.run_with_validation(db, request)

    assert result["total_count"] == 2
    for hotel in result["hotels"]:
        assert hotel["star_rating"] >= 5


@pytest.mark.anyio
async def test_list_hotels_by_amenities(list_hotels_tool, db):
    """Test filtering hotels by required amenities."""
    request = ListHotelsInput(amenities=["spa", "pool"])
    result = await list_hotels_tool.run_with_validation(db, request)

    assert result["total_count"] >= 1
    for hotel in result["hotels"]:
        hotel_amenities_lower = [a.lower() for a in hotel["amenities"]]
        assert "spa" in hotel_amenities_lower
        assert "pool" in hotel_amenities_lower


@pytest.mark.anyio
async def test_list_hotels_by_max_price(list_hotels_tool, db):
    """Test filtering hotels by maximum price per night."""
    request = ListHotelsInput(max_price_per_night=200.0)
    result = await list_hotels_tool.run_with_validation(db, request)

    # Hotels with at least one room under $200
    assert result["total_count"] >= 1
    for hotel in result["hotels"]:
        assert hotel["min_price"] <= 200.0


@pytest.mark.anyio
async def test_list_hotels_by_guest_capacity(list_hotels_tool, db):
    """Test filtering hotels by guest capacity."""
    request = ListHotelsInput(guests=6)
    result = await list_hotels_tool.run_with_validation(db, request)

    # Only Mountain Lodge Inn has cabin suite for 6 guests
    assert result["total_count"] >= 1


@pytest.mark.anyio
async def test_list_hotels_with_limit(list_hotels_tool, db):
    """Test limiting number of results."""
    request = ListHotelsInput(limit=2)
    result = await list_hotels_tool.run_with_validation(db, request)

    assert len(result["hotels"]) == 2
    assert result["total_count"] == 5  # Total count should reflect all matches


@pytest.mark.anyio
async def test_list_hotels_combined_filters(list_hotels_tool, db):
    """Test combining multiple filters."""
    request = ListHotelsInput(
        location="USA",
        min_star_rating=4,
        amenities=["wifi"]
    )
    result = await list_hotels_tool.run_with_validation(db, request)

    # All USA hotels with 4+ stars and wifi
    for hotel in result["hotels"]:
        assert hotel["star_rating"] >= 4
        assert hotel["country"] == "USA"


@pytest.mark.anyio
async def test_list_hotels_no_results(list_hotels_tool, db):
    """Test when no hotels match the criteria."""
    request = ListHotelsInput(location="Antarctica")
    result = await list_hotels_tool.run_with_validation(db, request)

    assert result["total_count"] == 0
    assert len(result["hotels"]) == 0


def test_list_hotels_tool_properties(list_hotels_tool):
    """Test tool properties."""
    assert list_hotels_tool.name == "list_hotels"
    assert "hotel" in list_hotels_tool.description.lower()
    assert "search" in list_hotels_tool.description.lower() or "retrieves" in list_hotels_tool.description.lower()

