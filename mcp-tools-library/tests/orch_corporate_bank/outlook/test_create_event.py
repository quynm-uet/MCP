"""Tests for create_event tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.outlook.tools.create_event import (
    CreateEvent,
    CreateEventInput,
)
from mcp_tools_library.orch_corporate_bank.outlook.models import ImportanceEnum, RecurrenceEnum, ShowAsEnum
from mcp_core.tool import Tool


class TestCreateEvent:
    """Test suite for create_event tool."""

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_event_success(self, db_with_initial_data, anyio_backend):
        """Test successful event creation."""
        tool = CreateEvent()
        request = CreateEventInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            subject="Test Meeting",
            start="2025-02-15T10:00:00",
            end="2025-02-15T11:00:00",
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert response.event_id is not None
        assert response.subject == "Test Meeting"
        assert response.start == "2025-02-15T10:00:00"
        assert response.end == "2025-02-15T11:00:00"
        assert response.calendar_id == request.calendar_id

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_event_with_optional_fields(
        self, db_with_initial_data, anyio_backend
    ):
        """Test event creation with optional fields."""
        tool = CreateEvent()
        request = CreateEventInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            subject="Important Meeting",
            start="2025-02-15T14:00:00",
            end="2025-02-15T15:00:00",
            timeZone="Eastern Standard Time",
            location="Conference Room A",
            body="<p>Discuss Q1 results</p>",
            requiredAttendees="alice@corporatebank.com;bob@corporatebank.com",
            optionalAttendees="carol@corporatebank.com",
            importance=ImportanceEnum.HIGH,
            showAs=ShowAsEnum.BUSY,
            isReminderOn=True,
            reminderMinutesBeforeStart=30,
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.event_id is not None
        assert response.subject == "Important Meeting"
        assert response.location == "Conference Room A"
        assert response.importance == "high"
        assert response.showAs == "busy"
        assert response.isReminderOn is True
        assert response.reminderMinutesBeforeStart == 30

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_event_with_recurrence(
        self, db_with_initial_data, anyio_backend
    ):
        """Test creating a recurring event."""
        tool = CreateEvent()
        request = CreateEventInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            subject="Weekly Team Standup",
            start="2025-02-17T09:00:00",
            end="2025-02-17T09:30:00",
            recurrence=RecurrenceEnum.WEEKLY,
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.event_id is not None
        assert response.recurrence == "weekly"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_event_all_day(self, db_with_initial_data, anyio_backend):
        """Test creating an all-day event."""
        tool = CreateEvent()
        request = CreateEventInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            subject="Company Holiday",
            start="2025-03-01T00:00:00",
            end="2025-03-01T23:59:59",
            isAllDay=True,
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.event_id is not None
        assert response.isAllDay is True

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_event_calendar_not_found(
        self, db_with_initial_data, anyio_backend
    ):
        """Test error when calendar doesn't exist."""
        tool = CreateEvent()
        request = CreateEventInput(
            calendar_id="nonexistent-calendar-id",
            subject="Test Meeting",
            start="2025-02-15T10:00:00",
            end="2025-02-15T11:00:00",
        )

        with pytest.raises(Tool.ExecutionError) as exc_info:
            await tool.run(db_with_initial_data, request)

        assert "not found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_event_sets_organizer(
        self, db_with_initial_data, anyio_backend
    ):
        """Test that organizer is set from calendar owner."""
        tool = CreateEvent()
        request = CreateEventInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            subject="Test Meeting",
            start="2025-02-15T10:00:00",
            end="2025-02-15T11:00:00",
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.organizer is not None
        assert "@corporatebank.com" in response.organizer

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_event_generates_unique_id(
        self, db_with_initial_data, anyio_backend
    ):
        """Test that each event gets a unique ID."""
        tool = CreateEvent()
        request1 = CreateEventInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            subject="Meeting 1",
            start="2025-02-15T10:00:00",
            end="2025-02-15T11:00:00",
        )
        request2 = CreateEventInput(
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            subject="Meeting 2",
            start="2025-02-15T14:00:00",
            end="2025-02-15T15:00:00",
        )

        response1 = await tool.run(db_with_initial_data, request1)
        response2 = await tool.run(db_with_initial_data, request2)

        assert response1.event_id != response2.event_id
