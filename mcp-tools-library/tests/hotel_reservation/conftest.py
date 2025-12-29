"""Pytest fixtures for Hotel Reservation tests."""

import os
import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.hotel_reservation.tools.list_hotels import ListHotelsTool
from mcp_tools_library.hotel_reservation.tools.get_hotel import GetHotelTool
from mcp_tools_library.hotel_reservation.tools.check_availability import CheckAvailabilityTool
from mcp_tools_library.hotel_reservation.tools.book_hotel import BookHotelTool
from mcp_tools_library.hotel_reservation.tools.list_bookings import ListBookingsTool


# Path to initial data and models module
HOTEL_RESERVATION_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "..",
    "src",
    "mcp_tools_library",
    "hotel_reservation"
)
INITIAL_DATA_DIR = os.path.join(HOTEL_RESERVATION_DIR, "initial_data")


@pytest.fixture
def db() -> InMemoryDatabase:
    """Create a fresh database with initial data for each test."""
    # Use additional_sources to properly register models and load data
    database = InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "hotel": (INITIAL_DATA_DIR, "mcp_tools_library.hotel_reservation.models")
        }
    )
    return database


@pytest.fixture
def list_hotels_tool() -> ListHotelsTool:
    """Create ListHotelsTool instance."""
    return ListHotelsTool()


@pytest.fixture
def get_hotel_tool() -> GetHotelTool:
    """Create GetHotelTool instance."""
    return GetHotelTool()


@pytest.fixture
def check_availability_tool() -> CheckAvailabilityTool:
    """Create CheckAvailabilityTool instance."""
    return CheckAvailabilityTool()


@pytest.fixture
def book_hotel_tool() -> BookHotelTool:
    """Create BookHotelTool instance."""
    return BookHotelTool()


@pytest.fixture
def list_bookings_tool() -> ListBookingsTool:
    """Create ListBookingsTool instance."""
    return ListBookingsTool()

