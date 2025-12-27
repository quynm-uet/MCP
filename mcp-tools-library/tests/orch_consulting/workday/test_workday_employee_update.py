import pytest
import pathlib

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_consulting.workday.tools.workday_employee_update import (
    WorkdayEmployeeUpdateTool,
    WorkdayEmployeeUpdateInput,
    WorkdayEmployeeEditableFields,
)
from mcp_tools_library.orch_consulting.workday.models import Employee


@pytest.fixture
def db_with_data():
    base = pathlib.Path(__file__).parents[3]
    data_dir = (
        base
        / "src"
        / "mcp_tools_library"
        / "orch_consulting"
        / "workday"
        / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "workday": (
                str(data_dir),
                "mcp_tools_library.orch_consulting.workday.models",
            )
        }
    )


@pytest.fixture
def tool():
    return WorkdayEmployeeUpdateTool()


@pytest.mark.anyio
async def test_employee_update_success(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayEmployeeUpdateInput(
        employee_id=emp.employee_id,
        fields=WorkdayEmployeeEditableFields(city="Chicago")
    )

    result = await tool.run_with_validation(db_with_data, input_data)
    assert result["success"] is True

    updated = db_with_data.get_by_id(Employee, emp.employee_id)
    assert updated.city == "Chicago"


@pytest.mark.anyio
async def test_employee_update_employee_not_found(db_with_data, tool):
    input_data = WorkdayEmployeeUpdateInput(
        employee_id="EMP-DOES-NOT-EXIST",
        fields=WorkdayEmployeeEditableFields(city="Boston")
    )

    with pytest.raises(tool.ExecutionError, match="does not exist"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_employee_update_empty_fields(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayEmployeeUpdateInput(
        employee_id=emp.employee_id,
        fields=WorkdayEmployeeEditableFields()
    )

    with pytest.raises(tool.ExecutionError, match="No valid non-null fields"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_employee_update_unsupported_field(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    with pytest.raises(Exception):
        WorkdayEmployeeEditableFields(foo="bar")


@pytest.mark.anyio
async def test_employee_update_multiple_fields(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayEmployeeUpdateInput(
        employee_id=emp.employee_id,
        fields=WorkdayEmployeeEditableFields(
            emergency_contact_name="Alice",
            visa_type="H1B"
        )
    )

    result = await tool.run_with_validation(db_with_data, input_data)
    assert result["success"] is True

    upd = db_with_data.get_by_id(Employee, emp.employee_id)
    assert upd.emergency_contact_name == "Alice"
    assert upd.visa_type == "H1B"


@pytest.mark.anyio
async def test_employee_update_none_value(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayEmployeeUpdateInput(
        employee_id=emp.employee_id,
        fields=WorkdayEmployeeEditableFields(city=None)
    )

    result = await tool.run_with_validation(db_with_data, input_data)
    assert result["success"] is True

    updated = db_with_data.get_by_id(Employee, emp.employee_id)

    assert updated.city == emp.city
