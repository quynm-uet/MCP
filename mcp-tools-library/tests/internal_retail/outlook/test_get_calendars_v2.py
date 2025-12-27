import pytest
from mcp_tools_library.internal_retail.outlook.tools.get_calendars_v2 import GetCalendarsV2Tool


@pytest.fixture
def tested_tool():
    return GetCalendarsV2Tool()


@pytest.mark.anyio
class TestGetCalendarsV2Tool:

    async def test_get_calendars_success(self, tested_tool, real_db):
        """Should retrieve all calendars."""
        request = {}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "value" in result
        assert len(result["value"]) == 1
        assert result["value"][0]["id"] is not None
        assert result["value"][0]["name"] == "Calendar"
        assert "owner" in result["value"][0]
        assert result["value"][0]["owner"]["name"] == "John Doe"


