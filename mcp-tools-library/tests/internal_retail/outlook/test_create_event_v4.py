import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.create_event_v4 import CreateEventV4Tool
from mcp_tools_library.internal_retail.outlook.models import GraphCalendarEventClientReceive


@pytest.fixture
def tested_tool():
    return CreateEventV4Tool()


@pytest.mark.anyio
class TestCreateEventV4Tool:

    async def test_create_event_success(self, tested_tool, real_db):
        """Should successfully create a calendar event."""
        initial_count = len(real_db.get_all(GraphCalendarEventClientReceive))
        
        request = {
            "table": "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            "subject": "New Meeting",
            "start": "2024-03-01T10:00:00",
            "end": "2024-03-01T11:00:00",
            "timeZone": "Pacific Standard Time",
            "location": "Conference Room B",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["subject"] == "New Meeting"
        assert result["id"] is not None
        
        # Verify event was created
        events = real_db.get_all(GraphCalendarEventClientReceive)
        assert len(events) == initial_count + 1
        
        new_event = next((e for e in events if e.id == result["id"]), None)
        assert new_event is not None
        assert new_event.subject == "New Meeting"
        assert new_event.location == "Conference Room B"

    async def test_create_event_calendar_not_found(self, tested_tool, real_db):
        """Should raise an error if calendar does not exist."""
        request = {
            "table": "NONEXISTENT",
            "subject": "Test",
            "start": "2024-03-01T10:00:00",
            "end": "2024-03-01T11:00:00",
            "timeZone": "Pacific Standard Time",
        }
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)


