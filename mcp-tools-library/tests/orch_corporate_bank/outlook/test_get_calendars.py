"""Tests for get_calendars tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.outlook.tools.get_calendars import (
    GetCalendars,
    GetCalendarsInput,
)


class TestGetCalendars:
    """Test suite for get_calendars tool."""

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_calendars_success(self, db_with_initial_data, anyio_backend):
        """Test successful retrieval of calendars."""
        tool = GetCalendars()
        request = GetCalendarsInput()

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert hasattr(response, "value")
        assert isinstance(response.value, list)
        assert len(response.value) >= 3  # At least 3 calendars from initial_data

        # Verify calendar structure
        calendar = response.value[0]
        assert "calendar_id" in calendar
        assert "name" in calendar
        assert "owner_email" in calendar

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_calendars_contains_expected_data(
        self, db_with_initial_data, anyio_backend
    ):
        """Test that calendars contain expected data."""
        tool = GetCalendars()
        request = GetCalendarsInput()

        response = await tool.run(db_with_initial_data, request)

        # Check for specific calendar
        calendar_ids = [cal["calendar_id"] for cal in response.value]
        assert any("AAMkAGI2" in cid for cid in calendar_ids)

        # Check for owner emails
        owner_emails = [cal["owner_email"] for cal in response.value]
        assert any("@corporatebank.com" in email for email in owner_emails)

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_calendars_idempotent(self, db_with_initial_data, anyio_backend):
        """Test that multiple calls return consistent results."""
        tool = GetCalendars()
        request = GetCalendarsInput()

        response1 = await tool.run(db_with_initial_data, request)
        response2 = await tool.run(db_with_initial_data, request)

        assert len(response1.value) == len(response2.value)
        assert response1.value[0]["calendar_id"] == response2.value[0]["calendar_id"]
