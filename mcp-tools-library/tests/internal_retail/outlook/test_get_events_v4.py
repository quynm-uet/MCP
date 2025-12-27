import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.get_events_v4 import GetEventsV4Tool
from mcp_tools_library.internal_retail.outlook.models import GraphCalendarEventClientReceive


@pytest.fixture
def tested_tool():
    return GetEventsV4Tool()


@pytest.mark.anyio
class TestGetEventsV4Tool:

    async def test_get_events_success(self, tested_tool, real_db):
        """Should successfully retrieve events from calendar."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {"table": calendar_id}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "value" in result
        assert len(result["value"]) == 2  # Two events in test data
        assert all("id" in event and "subject" in event for event in result["value"])

    async def test_get_events_calendar_not_found(self, tested_tool, real_db):
        """Should raise error if calendar doesn't exist."""
        request = {"table": "NONEXISTENT"}
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_get_events_with_filter(self, tested_tool, real_db):
        """Should filter events by date."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "$filter": "start ge '2024-05-01T00:00:00'",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "value" in result
        # Should filter to events after May 1, 2024
        assert len(result["value"]) >= 1

    async def test_get_events_with_orderby(self, tested_tool, real_db):
        """Should order events by specified field."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "$orderby": "start asc",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "value" in result
        if len(result["value"]) > 1:
            starts = [event.get("start") for event in result["value"] if event.get("start")]
            # Verify ascending order
            for i in range(len(starts) - 1):
                if starts[i] and starts[i + 1]:
                    assert starts[i] <= starts[i + 1]

    async def test_get_events_with_top(self, tested_tool, real_db):
        """Should limit results with top parameter."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "$top": 1,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) <= 1

    async def test_get_events_with_skip(self, tested_tool, real_db):
        """Should skip specified number of events."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request_all = {"table": calendar_id}
        result_all = await tested_tool.run_with_validation(real_db, request_all)
        total_count = len(result_all["value"])
        
        request_skip = {
            "table": calendar_id,
            "$skip": 1,
        }
        result_skip = await tested_tool.run_with_validation(real_db, request_skip)
        
        assert len(result_skip["value"]) == total_count - 1

    async def test_get_events_empty_result(self, tested_tool, real_db):
        """Should return empty list when no events match filter."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {
            "table": calendar_id,
            "$filter": "start ge '2099-01-01T00:00:00'",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["value"] == []

    async def test_get_events_returns_all_fields(self, tested_tool, real_db):
        """Should return all event fields."""
        calendar_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA="
        
        request = {"table": calendar_id}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) > 0
        event = result["value"][0]
        assert "id" in event
        assert "subject" in event
        assert "start" in event
        assert "end" in event


