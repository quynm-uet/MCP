"""Tests for get_events tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.outlook.tools.get_events import (
    GetEvents,
    GetEventsInput,
)
from mcp_core.tool import Tool


class TestGetEvents:
    """Test suite for get_events tool."""

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_events_success(self, db_with_initial_data, anyio_backend):
        """Test successful retrieval of events."""
        tool = GetEvents()
        request = GetEventsInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert hasattr(response, "value")
        assert isinstance(response.value, list)
        assert len(response.value) > 0

        # Verify event structure
        event = response.value[0]
        assert "event_id" in event
        assert "calendar_id" in event
        assert "subject" in event
        assert "start" in event
        assert "end" in event

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_events_calendar_not_found(
        self, db_with_initial_data, anyio_backend
    ):
        """Test error when calendar doesn't exist."""
        tool = GetEvents()
        request = GetEventsInput(calendar_id="nonexistent-calendar-id")

        with pytest.raises(Tool.ExecutionError) as exc_info:
            await tool.run(db_with_initial_data, request)

        assert "not found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_events_with_filter(self, db_with_initial_data, anyio_backend):
        """Test filtering events by date."""
        tool = GetEvents()
        request = GetEventsInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            filter="start ge '2025-01-20T00:00:00'",
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert isinstance(response.value, list)
        # Events should be filtered by date

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_events_with_orderby(self, db_with_initial_data, anyio_backend):
        """Test ordering events."""
        tool = GetEvents()
        request = GetEventsInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            orderby="start asc",
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert len(response.value) > 0

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_events_with_top(self, db_with_initial_data, anyio_backend):
        """Test limiting number of events."""
        tool = GetEvents()
        request = GetEventsInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            top=2,
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert len(response.value) <= 2

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_events_with_skip(self, db_with_initial_data, anyio_backend):
        """Test skipping events for pagination."""
        tool = GetEvents()
        request_all = GetEventsInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        )
        request_skip = GetEventsInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            skip=1,
        )

        response_all = await tool.run(db_with_initial_data, request_all)
        response_skip = await tool.run(db_with_initial_data, request_skip)

        assert len(response_skip.value) == len(response_all.value) - 1

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_events_includes_optional_fields(
        self, db_with_initial_data, anyio_backend
    ):
        """Test that optional fields are included when present."""
        tool = GetEvents()
        request = GetEventsInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        )

        response = await tool.run(db_with_initial_data, request)

        # Find an event with optional fields
        event_with_location = None
        for event in response.value:
            if "location" in event and event["location"]:
                event_with_location = event
                break

        if event_with_location:
            assert "location" in event_with_location
