import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.workday.models import Employee
from mcp_tools_library.internal_retail.workday.tools.get_items_tool import GetItemsTool


@pytest.fixture(scope="function")
def real_db():
    """Prepare in-memory DB loaded with Employee mock data from initial_data."""
    db = InMemoryDatabase()
    db._store = {}
    db._stem_to_model_cls = {"Employees": Employee}

    employees = [
        Employee.model_validate({
            "employee_id": "EMP-001",
            "email": "jane.doe@contoso.com",
            "name": "Jane Doe",
            "employment_status": "Active",
            "department": "Operations",
            "manager_id": "EMP-005",
            "site_id": "DC-NV",
            "tax_withholding_state": "TX"
        }),
        Employee.model_validate({
            "employee_id": "EMP-002",
            "email": "john.smith@contoso.com",
            "name": "John Smith",
            "employment_status": "Active",
            "department": "Fulfillment",
            "supervisor_id": "EMP-010",
            "site_id": "DC-CA",
            "tax_withholding_state": "CA"
        }),
        Employee.model_validate({
            "employee_id": "EMP-003",
            "email": "sofia.lee@contoso.com",
            "name": "Sofia Lee",
            "employment_status": "Active",
            "department": "HR",
            "site_id": "HQ-NY"
        }),
        Employee.model_validate({
            "employee_id": "EMP-004",
            "email": "ryan.taylor@contoso.com",
            "name": "Ryan Taylor",
            "employment_status": "Active",
            "department": "Finance",
            "manager_id": "EMP-007",
            "site_id": "HQ-NY",
            "tax_withholding_state": "NY"
        }),
        Employee.model_validate({
            "employee_id": "EMP-005",
            "email": "alex.boss@contoso.com",
            "name": "Alex Boss",
            "employment_status": "Active",
            "department": "Operations",
            "site_id": "HQ-NV"
        }),
    ]

    db._store[Employee] = employees
    return db


@pytest.fixture
def tested_tool():
    return GetItemsTool()


@pytest.mark.anyio
class TestGetItemsTool:
    async def test_get_all_employees(self, tested_tool, real_db):
        """Should return all employee records."""
        request = {"table": "Employees"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 5
        first = validated.items[0]
        assert "employee_id" in first
        assert "name" in first

    async def test_filter_with_eq_operator(self, tested_tool, real_db):
        """Should filter by department name using OData eq operator."""
        request = {"table": "Employees", "filter": "department eq 'Operations'"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        depts = [i["department"] for i in validated.items]
        assert all(d == "Operations" for d in depts)
        assert len(depts) == 2

    async def test_filter_with_ne_operator(self, tested_tool, real_db):
        """Test OData filter with not equal operator."""
        request = {
            "table": "Employees",
            "filter": "department ne 'Operations'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 3
        depts = [i["department"] for i in validated.items]
        assert "Operations" not in depts

    async def test_filter_with_and_operator(self, tested_tool, real_db):
        """Test OData filter with AND operator."""
        request = {
            "table": "Employees",
            "filter": "department eq 'Operations' and site_id eq 'DC-NV'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 1
        assert validated.items[0]["employee_id"] == "EMP-001"
        assert validated.items[0]["department"] == "Operations"
        assert validated.items[0]["site_id"] == "DC-NV"

    async def test_filter_with_or_operator(self, tested_tool, real_db):
        """Test OData filter with OR operator."""
        request = {
            "table": "Employees",
            "filter": "department eq 'HR' or department eq 'Finance'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        depts = [i["department"] for i in validated.items]
        assert set(depts) == {"HR", "Finance"}
        assert len(depts) == 2

    async def test_filter_with_gt_operator(self, tested_tool, real_db):
        """Test OData filter with greater than operator."""
        request = {
            "table": "Employees",
            "filter": "employee_id gt 'EMP-002'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            assert item["employee_id"] > "EMP-002"

    async def test_filter_with_ge_operator(self, tested_tool, real_db):
        """Test OData filter with greater than or equal operator."""
        request = {
            "table": "Employees",
            "filter": "employee_id ge 'EMP-003'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            assert item["employee_id"] >= "EMP-003"
        assert len(validated.items) == 3  # EMP-003, EMP-004, EMP-005

    async def test_filter_with_lt_operator(self, tested_tool, real_db):
        """Test OData filter with less than operator."""
        request = {
            "table": "Employees",
            "filter": "employee_id lt 'EMP-003'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            assert item["employee_id"] < "EMP-003"
        assert len(validated.items) == 2  # EMP-001, EMP-002

    async def test_filter_with_le_operator(self, tested_tool, real_db):
        """Test OData filter with less than or equal operator."""
        request = {
            "table": "Employees",
            "filter": "employee_id le 'EMP-003'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            assert item["employee_id"] <= "EMP-003"
        assert len(validated.items) == 3  # EMP-001, EMP-002, EMP-003

    async def test_filter_invalid_syntax(self, tested_tool, real_db):
        """Test that invalid OData filter syntax raises an error."""
        request = {
            "table": "Employees",
            "filter": "invalid filter syntax"
        }
        with pytest.raises(Tool.ExecutionError, match="Failed to parse OData filter"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_select_specific_fields(self, tested_tool, real_db):
        """Should project only requested fields using comma-separated string."""
        request = {"table": "Employees", "select": "employee_id,email"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            assert "employee_id" in item
            assert "email" in item

    async def test_select_includes_primary_keys(self, tested_tool, real_db):
        """Test that select always includes primary keys even if not specified."""
        request = {
            "table": "Employees",
            "select": "name"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        # Primary key (employee_id) should be included automatically
        for item in validated.items:
            assert "employee_id" in item
            assert "name" in item

    async def test_orderby_ascending(self, tested_tool, real_db):
        """Should sort by name in ascending order."""
        request = {"table": "Employees", "orderby": "name asc"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        names = [i["name"] for i in validated.items]
        assert names == sorted(names)

    async def test_orderby_descending(self, tested_tool, real_db):
        """Should sort by name in descending order."""
        request = {"table": "Employees", "orderby": "name desc"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        names = [i["name"] for i in validated.items]
        assert names == sorted(names, reverse=True)

    async def test_top_parameter(self, tested_tool, real_db):
        """Should limit number of results with 'top'."""
        request = {"table": "Employees", "top": 3}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 3

    async def test_skip_parameter(self, tested_tool, real_db):
        """Should skip items for pagination."""
        request = {"table": "Employees", "skip": 2, "top": 2}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        # Should return items after skipping the first two
        assert len(validated.items) <= 2

    async def test_skip_and_top_pagination(self, tested_tool, real_db):
        """Test pagination using skip and top together."""
        # Get first page
        page1_request = {"table": "Employees", "skip": 0, "top": 2, "orderby": "employee_id asc"}
        result1 = await tested_tool.run_with_validation(real_db, page1_request)
        validated1 = tested_tool.output_model.model_validate(result1)

        # Get second page
        page2_request = {"table": "Employees", "skip": 2, "top": 2, "orderby": "employee_id asc"}
        result2 = await tested_tool.run_with_validation(real_db, page2_request)
        validated2 = tested_tool.output_model.model_validate(result2)

        # Ensure no overlap
        ids1 = {item["employee_id"] for item in validated1.items}
        ids2 = {item["employee_id"] for item in validated2.items}
        assert len(ids1.intersection(ids2)) == 0

    async def test_combined_all_parameters(self, tested_tool, real_db):
        """Test combining filter, select, orderby, skip, and top."""
        request = {
            "table": "Employees",
            "filter": "employment_status eq 'Active'",
            "select": "employee_id,name",
            "orderby": "employee_id asc",
            "skip": 0,
            "top": 10
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        # Verify select (only employee_id and name should be present)
        for item in validated.items:
            assert "employee_id" in item
            assert "name" in item

        # Verify top
        assert len(validated.items) <= 10

    async def test_filter_no_match_returns_empty(self, tested_tool, real_db):
        """Should return empty list if filter matches nothing."""
        request = {"table": "Employees", "filter": "department eq 'Nonexistent'"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.items == []

    async def test_unknown_table_raises(self, tested_tool, real_db):
        """Should raise if table name is invalid."""
        request = {"table": "Nonexistent"}
        with pytest.raises(Tool.ExecutionError, match="Input validation failed"):
            await tested_tool.run_with_validation(real_db, request)

    def test_tool_properties(self, tested_tool):
        """Test that the tool has the correct properties."""
        assert tested_tool.name == "get_items"
        assert "odata" in tested_tool.description.lower() or "OData" in tested_tool.description

        # Test input schema
        properties = tested_tool.input_schema.get("properties", {})
        assert "filter" in properties
        assert "select" in properties
        assert "orderby" in properties
        assert "top" in properties
        assert "skip" in properties

        # Test output schema
        assert "items" in tested_tool.output_schema.get("required", [])
