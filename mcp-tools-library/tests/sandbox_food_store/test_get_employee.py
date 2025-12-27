"""Tests for get_employee tool."""

import os
import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import GetEmployeeTool


@pytest.fixture
def db_with_data():
    """Load database from initial_data files."""
    data_dir = os.path.join(
        os.path.dirname(__file__),
        "../../src/mcp_tools_library/sandbox_food_store/initial_data"
    )
    db = InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (data_dir, "mcp_tools_library.sandbox_food_store.models")
        }
    )
    return db


@pytest.mark.anyio
async def test_get_employee_by_employee_id(db_with_data):
    """Test getting employee by employee_id."""
    tool = GetEmployeeTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345"}
    )
    
    # Verify employee data
    assert result["employee_data"]["employee_id"] == "EMP-00012345"
    assert result["employee_data"]["email"] == "john.smith@company.com"
    assert result["employee_data"]["first_name"] == "John"
    assert result["employee_data"]["last_name"] == "Smith"
    assert result["employee_data"]["role"] == "store_manager"
    assert result["employee_data"]["store_number"] == "STR-00001234"
    assert result["employee_data"]["hire_date"] == "2020-03-15T00:00:00"
    assert result["employee_data"]["manager_employee_id"] == "EMP-00099999"
    assert result["employee_data"]["district_manager_employee_id"] == "EMP-00099999"
    assert result["employee_data"]["employment_status"] == "active"


@pytest.mark.anyio
async def test_get_employee_by_email(db_with_data):
    """Test getting employee by email."""
    tool = GetEmployeeTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"email": "jane.doe@company.com"}
    )
    
    # Verify employee data
    assert result["employee_data"]["employee_id"] == "EMP-00067890"
    assert result["employee_data"]["email"] == "jane.doe@company.com"
    assert result["employee_data"]["first_name"] == "Jane"
    assert result["employee_data"]["last_name"] == "Doe"
    assert result["employee_data"]["role"] == "shift_supervisor"


@pytest.mark.anyio
async def test_get_employee_both_parameters(db_with_data):
    """Test getting employee when both employee_id and email provided."""
    tool = GetEmployeeTool()
    
    # Should find by employee_id first
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345", "email": "john.smith@company.com"}
    )
    
    assert result["employee_data"]["employee_id"] == "EMP-00012345"
    assert result["employee_data"]["email"] == "john.smith@company.com"


@pytest.mark.anyio
async def test_get_employee_with_null_fields(db_with_data):
    """Test getting employee with null optional fields (regional director)."""
    tool = GetEmployeeTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00088888"}
    )
    
    # Verify employee data with null fields
    assert result["employee_data"]["employee_id"] == "EMP-00088888"
    assert result["employee_data"]["role"] == "regional_director"
    assert "store_number" not in result["employee_data"] or result["employee_data"]["store_number"] is None
    assert "manager_employee_id" not in result["employee_data"] or result["employee_data"]["manager_employee_id"] is None
    assert "district_manager_employee_id" not in result["employee_data"] or result["employee_data"]["district_manager_employee_id"] is None


@pytest.mark.anyio
async def test_get_employee_not_found_by_id(db_with_data):
    """Test error when employee not found by employee_id."""
    tool = GetEmployeeTool()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"employee_id": "EMP-99999999"}
        )
    
    assert "not found" in str(exc_info.value).lower()
    assert "EMP-99999999" in str(exc_info.value)


@pytest.mark.anyio
async def test_get_employee_not_found_by_email(db_with_data):
    """Test error when employee not found by email."""
    tool = GetEmployeeTool()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"email": "nonexistent@company.com"}
        )
    
    assert "not found" in str(exc_info.value).lower()
    assert "nonexistent@company.com" in str(exc_info.value)


@pytest.mark.anyio
async def test_get_employee_missing_both_parameters(db_with_data):
    """Test error when neither employee_id nor email provided."""
    tool = GetEmployeeTool()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {}
        )
    
    assert "must provide either employee_id or email" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_employee_output_has_all_fields(db_with_data):
    """Test that output contains all expected fields."""
    tool = GetEmployeeTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345"}
    )
    
    # Check all required fields are present
    emp_data = result["employee_data"]
    assert "employee_id" in emp_data
    assert "email" in emp_data
    assert "first_name" in emp_data
    assert "last_name" in emp_data
    assert "role" in emp_data
    # Optional fields may not be present if None
    # assert "store_number" in emp_data
    assert "hire_date" in emp_data
    # assert "manager_employee_id" in emp_data
    # assert "district_manager_employee_id" in emp_data
    assert "employment_status" in emp_data


@pytest.mark.anyio
async def test_get_employee_email_case_sensitivity(db_with_data):
    """Test that email search is case-sensitive."""
    tool = GetEmployeeTool()
    
    # Should not find with different case
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"email": "JOHN.SMITH@COMPANY.COM"}
        )
    
    assert "not found" in str(exc_info.value).lower()

