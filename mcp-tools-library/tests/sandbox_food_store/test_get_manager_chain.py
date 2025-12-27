"""Tests for get_manager_chain tool."""

import os
import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store import Employee, EmployeeRole, EmploymentStatus
from mcp_tools_library.sandbox_food_store.tools import GetManagerChainTool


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
async def test_get_manager_chain_full_hierarchy(db_with_data):
    """Test getting full management chain for a barista."""
    tool = GetManagerChainTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00055555"}
    )
    
    # Verify direct manager (store manager)
    assert result["direct_manager"] is not None
    assert result["direct_manager"]["employee_id"] == "EMP-00012345"
    assert result["direct_manager"]["role"] == "store_manager"
    assert result["direct_manager"]["first_name"] == "John"
    assert result["direct_manager"]["last_name"] == "Smith"
    
    # Verify district manager
    assert result["district_manager"] is not None
    assert result["district_manager"]["employee_id"] == "EMP-00099999"
    assert result["district_manager"]["role"] == "district_manager"
    assert result["district_manager"]["first_name"] == "Sarah"
    
    # Verify regional director (from district manager's manager)
    assert result["regional_director"] is not None
    assert result["regional_director"]["employee_id"] == "EMP-00088888"
    assert result["regional_director"]["role"] == "regional_director"


@pytest.mark.anyio
async def test_get_manager_chain_store_manager(db_with_data):
    """Test getting management chain for a store manager."""
    tool = GetManagerChainTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345"}
    )
    
    # Verify direct manager (district manager)
    assert result["direct_manager"] is not None
    assert result["direct_manager"]["employee_id"] == "EMP-00099999"
    assert result["direct_manager"]["role"] == "district_manager"
    
    # Verify district manager
    assert result["district_manager"] is not None
    assert result["district_manager"]["employee_id"] == "EMP-00099999"
    assert result["district_manager"]["role"] == "district_manager"
    
    # Verify regional director
    assert result["regional_director"] is not None
    assert result["regional_director"]["employee_id"] == "EMP-00088888"


@pytest.mark.anyio
async def test_get_manager_chain_district_manager(db_with_data):
    """Test getting management chain for a district manager."""
    tool = GetManagerChainTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00099999"}
    )
    
    # Verify direct manager (regional director)
    assert result["direct_manager"] is not None
    assert result["direct_manager"]["employee_id"] == "EMP-00088888"
    assert result["direct_manager"]["role"] == "regional_director"
    
    # No district_manager_employee_id for district manager
    assert "district_manager" not in result or result["district_manager"] is None
    
    # No regional director above district manager in this structure
    assert "regional_director" not in result or result["regional_director"] is None


@pytest.mark.anyio
async def test_get_manager_chain_regional_director(db_with_data):
    """Test getting management chain for a regional director (top of chain)."""
    tool = GetManagerChainTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00088888"}
    )
    
    # Regional director has no managers
    assert "direct_manager" not in result or result["direct_manager"] is None
    assert "district_manager" not in result or result["district_manager"] is None
    assert "regional_director" not in result or result["regional_director"] is None


@pytest.mark.anyio
async def test_get_manager_chain_employee_not_found(db_with_data):
    """Test error when employee does not exist."""
    tool = GetManagerChainTool()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"employee_id": "EMP-99999999"}
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_manager_chain_missing_employee_id(db_with_data):
    """Test error when employee_id is missing."""
    tool = GetManagerChainTool()
    
    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {}
        )


@pytest.mark.anyio
async def test_get_manager_chain_output_fields(db_with_data):
    """Test that all expected fields are present in manager records."""
    tool = GetManagerChainTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00055555"}
    )
    
    # Check direct manager has all required fields
    dm = result["direct_manager"]
    assert dm is not None
    assert "employee_id" in dm
    assert "email" in dm
    assert "first_name" in dm
    assert "last_name" in dm
    assert "role" in dm
    assert "hire_date" in dm
    assert "employment_status" in dm
    
    # Verify values for this specific manager (who has store_number)
    if "store_number" in dm:
        assert dm["store_number"] == "STR-00001234"
    assert dm["email"] == "john.smith@company.com"
    assert dm["employment_status"] == "active"


@pytest.mark.anyio
async def test_get_manager_chain_partial_hierarchy(db_with_data):
    """Test employee with only direct manager, no district manager."""
    tool = GetManagerChainTool()
    
    # Use existing employee with partial hierarchy (from initial_data)
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00077777"}
    )
    
    # Has direct manager
    assert result["direct_manager"] is not None
    assert result["direct_manager"]["employee_id"] == "EMP-00012345"
    
    # No district manager
    assert "district_manager" not in result or result["district_manager"] is None
    
    # No regional director
    assert "regional_director" not in result or result["regional_director"] is None

