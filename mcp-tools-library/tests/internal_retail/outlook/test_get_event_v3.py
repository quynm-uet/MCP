import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.get_event_v3 import GetEventV3Tool
from mcp_tools_library.internal_retail.outlook.models import GraphCalendarEventClientReceive


@pytest.fixture
def tested_tool():
    return GetEventV3Tool()


@pytest.mark.anyio
class TestGetEventV3Tool:

    async def test_get_event_success(self, tested_tool, real_db):
        """Should successfully retrieve an event by ID."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "id": event_id,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["id"] == event_id
        assert result["subject"] == "Team Meeting"
        assert result["start"] is not None
        assert result["end"] is not None

    async def test_get_event_calendar_not_found(self, tested_tool, real_db):
        """Should raise error if calendar doesn't exist."""
        request = {
            "table": "NONEXISTENT",
            "id": "SOME_EVENT_ID",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_get_event_not_found(self, tested_tool, real_db):
        """Should raise error if event doesn't exist."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "id": "NONEXISTENT",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_get_event_wrong_calendar(self, tested_tool, real_db):
        """Should raise error if event belongs to different calendar."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "table": "WRONG_CALENDAR_ID",
            "id": event_id,
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_get_event_returns_all_fields(self, tested_tool, real_db):
        """Should return all event fields."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        event_id = "AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "table": calendar_id,
            "id": event_id,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify all expected fields are present
        assert "id" in result
        assert "subject" in result
        assert "start" in result
        assert "end" in result
        assert "organizer" in result
        assert "timeZone" in result or "time_zone" in result


