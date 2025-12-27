import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.employee_lookup import (
    EmployeeLookupTool,
    EmployeeLookupInput,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[2]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_food_store"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models",
            )
        },
    )


@pytest.fixture
def tool():
    return EmployeeLookupTool()


@pytest.mark.anyio
async def test_employee_lookup_by_id_success(db_with_data, tool):
    request = EmployeeLookupInput(
        employee_id="EMP-00012345"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "employee_data" in result

    employee = result["employee_data"]
    assert isinstance(employee, dict)

    assert employee["employee_id"] == "EMP-00012345"
    assert employee["email"] is not None
    assert employee["role"] is not None
    assert employee["store_number"] is not None
    assert employee["employment_status"] is not None


@pytest.mark.anyio
async def test_employee_lookup_by_email_success(db_with_data, tool):
    request = EmployeeLookupInput(
        email="john.smith@company.com"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "employee_data" in result

    employee = result["employee_data"]
    assert isinstance(employee, dict)

    assert employee["email"] == "john.smith@company.com"
    assert employee["employee_id"].startswith("EMP-")


@pytest.mark.anyio
async def test_employee_lookup_missing_parameters(db_with_data, tool):
    with pytest.raises(Exception) as exc:
        await tool.run_with_validation(
            db_with_data,
            EmployeeLookupInput(),
        )

    assert "must provide" in str(exc.value).lower()


@pytest.mark.anyio
async def test_employee_lookup_not_found(db_with_data, tool):
    request = EmployeeLookupInput(
        employee_id="EMP-99999999"
    )

    with pytest.raises(Exception) as exc:
        await tool.run_with_validation(db_with_data, request)

    assert "not found" in str(exc.value).lower()
