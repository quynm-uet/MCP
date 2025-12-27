import pytest
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.microsoft_teams.tools.get_team_details import (
    GetTeamDetails,
    GetTeamDetailsInput,
)


class TestGetTeamDetails:
    @pytest.fixture
    def tool(self):
        return GetTeamDetails()

    @pytest.mark.anyio
    async def test_success(self, tool):
        # Create an in-memory database for testing (tool returns placeholder values)
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        db._stem_to_model_cls = {}
        db._model_cls_to_stem = {}
        db._store = {}

        req = GetTeamDetailsInput(team_id="TEAM-1")
        result_model = await tool.run(db, req)
        result = result_model.model_dump()

        assert result.get("error") in (None, "")
        assert result["team_id"] == "TEAM-1"
        assert result["name"] == "Demo Team"
        assert result["members_count"] == 3

    def test_properties(self):
        tool = GetTeamDetails()
        assert tool.name == "get_team_details"
        assert "microsoft teams".split()[0].lower() in tool.description.lower()
        assert "team_id" in tool.input_schema.get("properties", {})
