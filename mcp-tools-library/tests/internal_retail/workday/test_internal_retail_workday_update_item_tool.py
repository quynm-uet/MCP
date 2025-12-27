import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.workday.tools.update_item_tool import UpdateItemTool
from mcp_tools_library.internal_retail.workday.models import (
    Employee,
    TimeOffRequest,
)


@pytest.fixture(scope="function")
def real_db():
    db = InMemoryDatabase()
    db._store = {}

    employees = [
        Employee.model_validate({
            "employee_id": "EMP-001",
            "email": "john@example.com",
            "name": "John Worker",
            "employment_status": "Active",
            "department": "Ops",
        }),
        Employee.model_validate({
            "employee_id": "EMP-002",
            "email": "alice@example.com",
            "name": "Alice Worker",
            "employment_status": "Active",
            "department": "Finance",
        }),
        Employee.model_validate({
            "employee_id": "EMP-006",
            "email": "test@example.com",
            "name": "Test Employee",
            "employment_status": "Active",
            "department": "IT",
            "tax_withholding_state": "CA",
        }),
    ]

    tors = [
        TimeOffRequest.model_validate({
            "employee_id": "EMP-001",
            "type": "PTO",
            "start_date": "2025-01-10",
            "end_date": "2025-01-12",
            "days": 2,
            "status": "submitted",
        }),
        TimeOffRequest.model_validate({
            "employee_id": "EMP-002",
            "type": "SICK",
            "start_date": "2025-02-01",
            "end_date": "2025-02-01",
            "status": "approved",
        }),
    ]

    db._store[Employee] = employees
    db._store[TimeOffRequest] = tors

    db._model_cls_to_stem = {
        Employee: "internal_retail_workday_employee",
        TimeOffRequest: "internal_retail_workday_timeoffrequest",
    }

    db._stem_to_model_cls = {
        "internal_retail_workday_employee": Employee,
        "internal_retail_workday_timeoffrequest": TimeOffRequest,
    }

    return db


@pytest.fixture
def tested_tool():
    return UpdateItemTool()


@pytest.mark.anyio
class TestUpdateItemTool:

    async def test_update_employee_success_by_id(self, tested_tool, real_db):
        request = {
            "table": "Employees",
            "id": "EMP-001",
            "item": {"department": "Logistics"}
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.result == []

        updated = next(emp for emp in real_db._store[Employee] if emp.employee_id == "EMP-001")
        assert updated.department == "Logistics"

    async def test_update_timeoff_success_by_filter(self, tested_tool, real_db):
        request = {
            "table": "TimeOffRequests",
            "filter": {"employee_id": "EMP-002", "start_date": "2025-02-01", "type": "SICK"},
            "item": {"status": "submitted"}
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)
        assert validated.result == []

        updated = next(t for t in real_db._store[TimeOffRequest] if t.employee_id == "EMP-002")
        assert updated.status == "submitted"

    async def test_missing_id_and_filter_raises(self, tested_tool, real_db):
        request = {"table": "Employees", "item": {"department": "Ops"}}

        with pytest.raises(Tool.ExecutionError, match="Either 'id' or 'filter'"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_unknown_table_raises(self, tested_tool, real_db):
        request = {
            "table": "Unicorns",
            "id": "MAGIC-001",
            "item": {"foo": "bar"}
        }

        with pytest.raises(Tool.ExecutionError, match="Input validation failed|Unknown table"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_item_not_found_raises(self, tested_tool, real_db):
        request = {
            "table": "Employees",
            "id": "EMP-404",
            "item": {"department": "Ops"}
        }

        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_update_with_none_values_ignored(self, tested_tool, real_db):
        """Test that None values in item are ignored and don't cause validation errors."""
        original_employee = next(emp for emp in real_db._store[Employee] if emp.employee_id == "EMP-006")
        original_email = original_employee.email
        original_name = original_employee.name
        original_employment_status = original_employee.employment_status

        request = {
            "table": "Employees",
            "filter": {"employee_id": "EMP-006"},
            "id": None,
            "item": {
                "email": None,
                "personal_email": None,
                "phone": None,
                "mailing_address": None,
                "preferred_name": None,
                "pronouns": None,
                "name": None,
                "employment_status": None,
                "time_zone": None,
                "tax_withholding_state": "TX",
                "site_id": None,
                "engagement_type": None,
                "manager_id": None,
                "supervisor_id": None,
                "department": None,
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.result == []

        updated = next(emp for emp in real_db._store[Employee] if emp.employee_id == "EMP-006")
        # Fields with None values should remain unchanged
        assert updated.email == original_email
        assert updated.name == original_name
        assert updated.employment_status == original_employment_status
        # Only tax_withholding_state should be updated
        assert updated.tax_withholding_state == "TX"

    async def test_update_with_all_none_values(self, tested_tool, real_db):
        """Test that update succeeds when all fields are None (no-op update)."""
        original_employee = next(emp for emp in real_db._store[Employee] if emp.employee_id == "EMP-001")
        original_department = original_employee.department

        request = {
            "table": "Employees",
            "id": "EMP-001",
            "item": {
                "email": None,
                "name": None,
                "employment_status": None,
                "department": None,
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.result == []

        # Employee should remain unchanged
        updated = next(emp for emp in real_db._store[Employee] if emp.employee_id == "EMP-001")
        assert updated.department == original_department

    async def test_update_timeoff_composite_key(self, tested_tool, real_db):
        target_id = "EMP-001_2025-01-10_PTO"

        request = {
            "table": "TimeOffRequests",
            "id": target_id,
            "item": {"days": 5}
        }

        await tested_tool.run_with_validation(real_db, request)

        updated = next(t for t in real_db._store[TimeOffRequest] if t.get_id() == target_id)
        assert updated.days == 5
