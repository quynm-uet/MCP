import pytest
from mcp_tools_library.internal_retail.servicenow.tools.get_tables import GetTables


@pytest.fixture
def tested_tool():
    return GetTables()


@pytest.mark.anyio
class TestGetTables:

    async def test_get_tables_success(self, tested_tool, real_db):
        """Should retrieve all available tables."""
        request = {}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tables" in result
        assert isinstance(result["tables"], list)
        assert len(result["tables"]) == 8
        
        # Verify all expected tables are present
        expected_tables = [
            "incident",
            "sn_customerservice_case",
            "sys_user",
            "core_company",
            "sys_user_group",
            "kb_knowledge",
            "label",
            "label_entry"
        ]
        
        for table in expected_tables:
            assert table in result["tables"]

    async def test_get_tables_empty_input(self, tested_tool, real_db):
        """Should work with empty input object."""
        request = {}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tables" in result
        assert len(result["tables"]) > 0
