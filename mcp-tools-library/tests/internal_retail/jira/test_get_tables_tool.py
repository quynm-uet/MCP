"""Tests for get_tables tool."""

import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.internal_retail.jira.tools.get_tables_tool import GetTablesTool


@pytest.fixture
def tested_tool():
    return GetTablesTool()


@pytest.mark.anyio
class TestGetTablesTool:

    async def test_get_tables_success(self, tested_tool):
        """Should list all tables from TableName enum."""
        db = InMemoryDatabase()
        request = {}
        result = await tested_tool.run_with_validation(db, request)
        validated = tested_tool.output_model.model_validate(result)

        # Should return all 7 tables from the enum
        assert len(validated.value) == 7
        assert "Tickets" in validated.value
        assert "Users" in validated.value
        assert "Comments" in validated.value
        assert "Watchers" in validated.value
        assert "IssueLinks" in validated.value
        assert "Fulfillments" in validated.value
        assert "Attachments" in validated.value

    async def test_returns_consistent_results(self, tested_tool):
        """Should return the same tables regardless of database content."""
        # Empty database
        db1 = InMemoryDatabase()
        db1._stem_to_model_cls = {}
        result1 = await tested_tool.run_with_validation(db1, {})

        # Database with some models
        db2 = InMemoryDatabase()
        db2._stem_to_model_cls = {"ticket": object}
        result2 = await tested_tool.run_with_validation(db2, {})

        # Both should return the same tables from the enum
        assert result1 == result2

    async def test_description_and_name_properties(self, tested_tool):
        """Basic sanity check for name/description metadata."""
        assert tested_tool.name == "get_tables"
        assert "tables" in tested_tool.description.lower()
