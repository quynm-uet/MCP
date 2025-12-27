import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.workday.models import Employee, Department
from mcp_tools_library.internal_retail.workday.tools.get_item_tool import GetItemTool


@pytest.fixture(scope="function")
def real_db():
    """Prepare an in-memory DB with mock Employee and Department data."""
    db = InMemoryDatabase()
    db._store = {}

    employees = [
        Employee.model_validate({
            "employee_id": "EMP-001",
            "email": "alice@example.com",
            "name": "Alice Smith",
            "employment_status": "Active",
            "department": "Engineering",
        }),
        Employee.model_validate({
            "employee_id": "EMP-002",
            "email": "bob@example.com",
            "name": "Bob Jones",
            "employment_status": "Active",
            "department": "Operations",
        }),
    ]

    departments = [
        Department.model_validate({
            "department_id": "DEPT-001",
            "department_name": "Engineering",
            "name": "Engineering",
            "hr_ops_alias": "eng-ops@example.com"
        }),
        Department.model_validate({
            "department_id": "DEPT-002",
            "department_name": "Operations",
            "name": "Operations",
            "hr_ops_alias": "ops@example.com"
        }),
    ]

    db._store[Employee] = employees
    db._store[Department] = departments
    db._stem_to_model_cls = {"Employees": Employee, "Departments": Department}
    return db


@pytest.fixture
def tested_tool():
    return GetItemTool()


@pytest.mark.anyio
class TestGetItemTool:
    async def test_get_employee_by_id(self, tested_tool, real_db):
        """Should retrieve a single Employee by its ID."""
        request = {"table": "Employees", "id": "EMP-001"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        props = validated.item.dynamicProperties
        assert props["employee_id"] == "EMP-001"
        assert props["name"] == "Alice Smith"
        assert props["employment_status"] == "Active"

    async def test_get_department_by_id(self, tested_tool, real_db):
        """Should retrieve a Department by its department_id."""
        request = {"table": "Departments", "id": "DEPT-001"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        props = validated.item.dynamicProperties
        assert props["department_id"] == "DEPT-001"
        assert props["department_name"] == "Engineering"
        assert props["hr_ops_alias"] == "eng-ops@example.com"

    async def test_select_fields(self, tested_tool, real_db):
        """Should return only selected fields."""
        request = {"table": "Employees", "id": "EMP-002", "select": ["employee_id", "name"]}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        props = validated.item.dynamicProperties
        assert set(props.keys()) == {"employee_id", "name"}

    async def test_item_not_found_raises(self, tested_tool, real_db):
        """Should raise an error if item does not exist."""
        request = {"table": "Employees", "id": "EMP-999"}
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_unknown_table_raises(self, tested_tool, real_db):
        """Should raise an error if table name is invalid."""
        request = {"table": "Nonexistent", "id": "ABC-123"}
        with pytest.raises(Tool.ExecutionError, match="Input validation failed"):
            await tested_tool.run_with_validation(real_db, request)
