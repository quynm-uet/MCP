import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.delete_event_v2 import DeleteEventV2Tool
from mcp_tools_library.internal_retail.outlook.models import GraphCalendarEventClientReceive


@pytest.fixture
def tested_tool():
    return DeleteEventV2Tool()


@pytest.mark.anyio
class TestDeleteEventV2Tool:

    async def test_delete_event_success(self, tested_tool, real_db):
        """Should successfully delete an event."""
        initial_count = len(real_db.get_all(GraphCalendarEventClientReceive))
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "calendar": calendar_id,
            "event": event_id,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify event was deleted
        events = real_db.get_all(GraphCalendarEventClientReceive)
        assert len(events) == initial_count - 1
        
        # Verify the specific event is gone
        deleted_event = next((e for e in events if e.id == event_id), None)
        assert deleted_event is None

    async def test_delete_event_calendar_not_found(self, tested_tool, real_db):
        """Should raise error if calendar doesn't exist."""
        request = {
            "calendar": "NONEXISTENT",
            "event": "SOME_EVENT_ID",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_delete_event_not_found(self, tested_tool, real_db):
        """Should raise error if event doesn't exist."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "calendar": calendar_id,
            "event": "NONEXISTENT",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_delete_event_wrong_calendar(self, tested_tool, real_db):
        """Should raise error if event belongs to different calendar."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        initial_count = len(real_db.get_all(GraphCalendarEventClientReceive))
        
        request = {
            "calendar": "WRONG_CALENDAR_ID",
            "event": event_id,
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)
        
        # Verify event was not deleted
        events = real_db.get_all(GraphCalendarEventClientReceive)
        assert len(events) == initial_count


