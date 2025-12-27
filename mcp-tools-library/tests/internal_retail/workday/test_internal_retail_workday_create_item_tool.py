import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.workday.tools.create_item_tool import CreateItemTool
from mcp_tools_library.internal_retail.workday.models import (
    TimeOffRequest,
    Employee,
)
from mcp_core.db.database import InMemoryDatabase


@pytest.fixture(scope="function")
def real_db():
    db = InMemoryDatabase()
    db._store = {}

    db._model_cls_to_stem = {
        Employee: "internal_retail_workday_employee",
        TimeOffRequest: "internal_retail_workday_timeoffrequest",
    }

    db._stem_to_model_cls = {
        "internal_retail_workday_employee": Employee,
        "internal_retail_workday_timeoffrequest": TimeOffRequest,
    }

    db._store[Employee] = [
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
    ]

    db._store[TimeOffRequest] = [
        TimeOffRequest.model_validate({
            "employee_id": "EMP-001",
            "type": "PTO",
            "start_date": "2025-01-10",
            "end_date": "2025-01-12",
            "days": 2,
            "status": "submitted",
        }),
    ]

    return db


@pytest.fixture
def tested_tool():
    return CreateItemTool()


@pytest.mark.anyio
class TestCreateItemTool:

    async def test_create_timeoff_success(self, tested_tool, real_db):
        request = {
            "table": "TimeOffRequests",
            "item": {
                "employee_id": "EMP-00001",
                "type": "PTO",
                "start_date": "2025-01-15",
                "end_date": "2025-01-16",
                "days": 2,
                "approver_id": "EMP-00002",
                "status": "submitted"
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.id == "EMP-00001_2025-01-15_PTO"
        assert any(i.start_date == "2025-01-15" for i in real_db._store[TimeOffRequest])

    async def test_create_employee_success(self, tested_tool, real_db):
        request = {
            "table": "Employees",
            "item": {
                "employee_id": "EMP-77777",
                "email": "new@example.com",
                "name": "New Guy",
                "employment_status": "Active",
                "department": "QA"
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.id == "EMP-77777"
        assert any(u.employee_id == "EMP-77777" for u in real_db._store[Employee])

    async def test_missing_required_field_raises(self, tested_tool, real_db):
        request = {
            "table": "TimeOffRequests",
            "item": {
                "type": "PTO",
                "start_date": "2025-01-01",
                "end_date": "2025-01-02",
            }
        }

        with pytest.raises(Tool.ExecutionError, match="Input validation failed|Validation failed"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_unknown_table_raises(self, tested_tool, real_db):
        request = {
            "table": "Dragons",
            "item": {"foo": "bar"}
        }

        with pytest.raises(Tool.ExecutionError, match="Input validation failed|Unknown table"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_item_persisted(self, tested_tool, real_db):
        request = {
            "table": "TimeOffRequests",
            "item": {
                "employee_id": "EMP-123",
                "type": "PTO",
                "start_date": "2025-05-05",
                "end_date": "2025-05-06",
                "days": 1,
                "status": "approved",
                "exception_note": "urgent case"
            }
        }

        await tested_tool.run_with_validation(real_db, request)

        saved = real_db._store[TimeOffRequest]
        assert len(saved) == 2
        new_item = saved[1]
        assert new_item.employee_id == "EMP-123"
        assert new_item.exception_note == "urgent case"

    async def test_validation_failure_on_model_construction(self, tested_tool, real_db):

        original_cls = TimeOffRequest

        class BrokenModel(original_cls):
            def __init__(self, **kwargs):
                raise ValueError("model error")

        real_db._model_cls_to_stem = {
            BrokenModel: "internal_retail_workday_timeoffrequest"
        }
        real_db._stem_to_model_cls = {
            "internal_retail_workday_timeoffrequest": BrokenModel
        }

        request = {
            "table": "TimeOffRequests",
            "item": {
                "employee_id": "EMP-1",
                "type": "PTO",
                "start_date": "2025-01-01",
                "end_date": "2025-01-02",
                "status": "submitted",
            }
        }

        with pytest.raises(Tool.ExecutionError, match="Failed to create item|Validation failed"):
            await tested_tool.run_with_validation(real_db, request)
