import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.update_event_v4 import UpdateEventV4Tool
from mcp_tools_library.internal_retail.outlook.models import GraphCalendarEventClientReceive


@pytest.fixture
def tested_tool():
    return UpdateEventV4Tool()


@pytest.mark.anyio
class TestUpdateEventV4Tool:

    async def test_update_event_success(self, tested_tool, real_db):
        """Should successfully update an event."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "id": event_id,
            "subject": "Updated Team Meeting",
            "start": "2024-02-01T11:00:00",
            "end": "2024-02-01T12:00:00",
            "timeZone": "Pacific Standard Time",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["id"] == event_id
        assert result["subject"] == "Updated Team Meeting"
        
        # Verify event was updated
        event = real_db.get_by_id(GraphCalendarEventClientReceive, event_id)
        assert event.subject == "Updated Team Meeting"
        assert event.start == "2024-02-01T11:00:00"
        assert event.end == "2024-02-01T12:00:00"

    async def test_update_event_with_location(self, tested_tool, real_db):
        """Should update event location."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "id": event_id,
            "subject": "Team Meeting",
            "start": "2024-02-01T10:00:00",
            "end": "2024-02-01T11:00:00",
            "timeZone": "Pacific Standard Time",
            "location": "Conference Room C",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["location"] == "Conference Room C"
        
        event = real_db.get_by_id(GraphCalendarEventClientReceive, event_id)
        assert event.location == "Conference Room C"

    async def test_update_event_with_attendees(self, tested_tool, real_db):
        """Should update event attendees."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "id": event_id,
            "subject": "Team Meeting",
            "start": "2024-02-01T10:00:00",
            "end": "2024-02-01T11:00:00",
            "timeZone": "Pacific Standard Time",
            "requiredAttendees": "alice@example.com;bob@example.com",
            "optionalAttendees": "carol@example.com",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["required_attendees"] == "alice@example.com;bob@example.com"
        assert result["optional_attendees"] == "carol@example.com"
        
        event = real_db.get_by_id(GraphCalendarEventClientReceive, event_id)
        assert event.required_attendees == "alice@example.com;bob@example.com"
        assert event.optional_attendees == "carol@example.com"

    async def test_update_event_with_importance(self, tested_tool, real_db):
        """Should update event importance."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "id": event_id,
            "subject": "Team Meeting",
            "start": "2024-02-01T10:00:00",
            "end": "2024-02-01T11:00:00",
            "timeZone": "Pacific Standard Time",
            "importance": "high",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["importance"] == "high"
        
        event = real_db.get_by_id(GraphCalendarEventClientReceive, event_id)
        assert event.importance.value == "high"

    async def test_update_event_with_recurrence(self, tested_tool, real_db):
        """Should update event recurrence."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "id": event_id,
            "subject": "Recurring Meeting",
            "start": "2024-02-01T10:00:00",
            "end": "2024-02-01T11:00:00",
            "timeZone": "Pacific Standard Time",
            "recurrence": "weekly",
            "recurrenceEnd": "2024-12-31",
            "numberOfOccurences": 10,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["recurrence"] == "weekly"
        assert result["recurrence_end"] == "2024-12-31"
        assert result["number_of_occurrences"] == 10
        
        event = real_db.get_by_id(GraphCalendarEventClientReceive, event_id)
        assert event.recurrence.value == "weekly"
        assert event.recurrence_end == "2024-12-31"
        assert event.number_of_occurrences == 10

    async def test_update_event_calendar_not_found(self, tested_tool, real_db):
        """Should raise error if calendar doesn't exist."""
        request = {
            "table": "NONEXISTENT",
            "id": "SOME_EVENT_ID",
            "subject": "Test",
            "start": "2024-02-01T10:00:00",
            "end": "2024-02-01T11:00:00",
            "timeZone": "Pacific Standard Time",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_update_event_not_found(self, tested_tool, real_db):
        """Should raise error if event doesn't exist."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "id": "NONEXISTENT",
            "subject": "Test",
            "start": "2024-02-01T10:00:00",
            "end": "2024-02-01T11:00:00",
            "timeZone": "Pacific Standard Time",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_update_event_updates_last_modified(self, tested_tool, real_db):
        """Should update last modified date time."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        event_before = real_db.get_by_id(GraphCalendarEventClientReceive, event_id)
        original_modified = event_before.last_modified_date_time
        
        request = {
            "table": calendar_id,
            "id": event_id,
            "subject": "Updated Subject",
            "start": "2024-02-01T10:00:00",
            "end": "2024-02-01T11:00:00",
            "timeZone": "Pacific Standard Time",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["last_modified_date_time"] is not None
        assert result["last_modified_date_time"] != original_modified
        
        event_after = real_db.get_by_id(GraphCalendarEventClientReceive, event_id)
        assert event_after.last_modified_date_time != original_modified

