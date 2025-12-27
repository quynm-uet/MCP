"""Tests for get_certifications tool."""

import os
import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store import Employee, EmployeeRole, EmploymentStatus
from mcp_tools_library.sandbox_food_store.tools import GetCertificationsTool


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
async def test_get_certifications_multiple(db_with_data):
    """Test getting multiple certifications for an employee."""
    tool = GetCertificationsTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345"}
    )
    
    assert len(result["certifications"]) == 2
    
    # Verify sorted by expiration_date ASC
    assert result["certifications"][0]["expiration_date"] == "2025-01-15T00:00:00"
    assert result["certifications"][1]["expiration_date"] == "2025-06-01T00:00:00"
    
    # Verify all required fields are present
    first_cert = result["certifications"][0]
    assert first_cert["id"] == "CERT-00000001"
    assert first_cert["employee_id"] == "EMP-00012345"
    assert first_cert["certification_type"] == "food_handler"
    assert first_cert["status"] == "active"
    assert first_cert["issue_date"] == "2024-01-15T00:00:00"


@pytest.mark.anyio
async def test_get_certifications_single(db_with_data):
    """Test getting certifications for an employee with two certifications."""
    tool = GetCertificationsTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00067890"}
    )
    
    assert len(result["certifications"]) == 2
    assert result["certifications"][0]["employee_id"] == "EMP-00067890"
    assert result["certifications"][0]["certification_type"] == "food_handler"


@pytest.mark.anyio
async def test_get_certifications_with_expired(db_with_data):
    """Test getting certifications including expired ones."""
    tool = GetCertificationsTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00055555"}
    )
    
    assert len(result["certifications"]) == 2
    # Has one expired and one active
    statuses = [cert["status"] for cert in result["certifications"]]
    assert "expired" in statuses
    assert "active" in statuses


@pytest.mark.anyio
async def test_get_certifications_employee_not_found(db_with_data):
    """Test error when employee does not exist."""
    tool = GetCertificationsTool()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"employee_id": "EMP-99999999"}
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_certifications_empty_result(db_with_data):
    """Test getting certifications for employee with no certifications."""
    tool = GetCertificationsTool()
    
    # Use existing employee without certifications (district manager)
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00099999"}
    )
    
    assert len(result["certifications"]) == 0
    assert result["certifications"] == []


@pytest.mark.anyio
async def test_get_certifications_missing_employee_id(db_with_data):
    """Test error when employee_id is missing."""
    tool = GetCertificationsTool()
    
    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {}
        )


@pytest.mark.anyio
async def test_get_certifications_sorts_correctly(db_with_data):
    """Test that certifications are sorted by expiration_date ascending."""
    tool = GetCertificationsTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345"}
    )
    
    # Extract expiration dates
    dates = [cert["expiration_date"] for cert in result["certifications"]]
    
    # Verify ascending order
    assert dates == sorted(dates)
    assert len(dates) == 2
    assert dates[0] < dates[1]
