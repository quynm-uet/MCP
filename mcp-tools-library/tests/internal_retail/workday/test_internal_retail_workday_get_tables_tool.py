import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.internal_retail.workday.models import (
    Employee,
    Department,
)
from mcp_tools_library.internal_retail.workday.tools.get_tables_tool import GetTablesTool


@pytest.fixture(scope="function")
def real_db():
    """Prepare an in-memory DB with a couple of Workday models."""
    db = InMemoryDatabase()
    db._store = {}
    db._stem_to_model_cls = {
        "employee": Employee,
        "department": Department,
    }
    return db


@pytest.fixture
def tested_tool():
    return GetTablesTool()


@pytest.mark.anyio
class TestGetTablesTool:
    async def test_get_tables_success(self, tested_tool, real_db):
        """Should list all registered tables in the Workday connector."""
        result = await tested_tool.run_with_validation(real_db, {})
        validated = tested_tool.output_model.model_validate(result)

        assert "Employee" in validated.tables
        assert "Department" in validated.tables
        assert sorted(validated.tables) == validated.tables

    async def test_empty_db_returns_models_from_module(self, tested_tool):
        """Should return models from module if db is empty."""
        db = InMemoryDatabase()
        db._stem_to_model_cls = {}

        result = await tested_tool.run_with_validation(db, {})
        validated = tested_tool.output_model.model_validate(result)

        assert any(name in validated.tables for name in ["Employee", "Department"])
        assert sorted(validated.tables) == validated.tables

    async def test_duplicate_names_removed_and_sorted(self, tested_tool):
        """Should deduplicate and sort table names correctly."""
        db = InMemoryDatabase()
        db._stem_to_model_cls = {
            "employee_1": Employee,
            "employee_2": Employee,
            "department": Department,
        }

        result = await tested_tool.run_with_validation(db, {})
        validated = tested_tool.output_model.model_validate(result)

        assert validated.tables == ["Department", "Employee"]

    async def test_name_and_description_properties(self, tested_tool):
        """Basic sanity check for name and description metadata."""
        assert tested_tool.name == "get_tables"
        assert "tables" in tested_tool.description.lower()
