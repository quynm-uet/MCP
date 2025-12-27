"""Tests for create_case tool."""

import pathlib
import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import CreateCaseTool
from mcp_tools_library.sandbox_food_store.models import (
    Case,
    CaseType,
    CasePriority,
    IncidentType,
)


@pytest.fixture
def db_with_test_data():
    """Load sandbox_food_store initial data through additional_sources."""
    base_dir = pathlib.Path(__file__).parents[2]
    data_dir = (
        base_dir / "src" / "mcp_tools_library" /
        "sandbox_food_store" / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models"
            )
        }
    )


@pytest.mark.anyio
async def test_create_case_success(db_with_test_data):
    """Test creating a case successfully using mock data."""
    tool = CreateCaseTool()

    result = await tool.run_with_validation(
        db_with_test_data,
        {
            "store_number": "STR-00001234",
            "contact_employee_id": "EMP-00012345",
            "case_type": "Facilities & Equipment",
            "priority": "High",
            "subject": "Espresso machine E3 error - store down",
            "description": "Primary espresso machine displaying E3 error code. Troubleshooting attempted. Store cannot serve espresso beverages.",
            "asset_id": "AST-00012345",
            "store_down": True,
            "incident_type": "equipment_malfunction"
        }
    )

    assert "case_id" in result
    assert result["case_id"].startswith("500Xx")
    assert "case_number" in result
    assert result["case_number"].startswith("0000")
    assert result["status"] == "New"

    # Verify case was created in database (initial data has 5 cases)
    cases = db_with_test_data.get_all(Case)
    assert len(cases) == 6  # 5 initial + 1 new
    created_case = cases[-1]  # Get the last one (newly created)
    assert created_case.reason == "Espresso machine E3 error - store down"
    assert created_case.priority == CasePriority.HIGH
    assert created_case.type == CaseType.FACILITIES_EQUIPMENT
    assert created_case.store_down is True
    assert created_case.equipment_asset_id == "AST-00012345"


@pytest.mark.anyio
async def test_create_case_without_optional_fields(db_with_test_data):
    """Test creating a case without optional fields."""
    tool = CreateCaseTool()

    result = await tool.run_with_validation(
        db_with_test_data,
        {
            "store_number": "STR-00001234",
            "contact_employee_id": "EMP-00012345",
            "case_type": "Retail IT & POS",
            "priority": "Medium",
            "subject": "General IT inquiry",
            "description": "Need help setting up printer in back office."
        }
    )

    assert "case_id" in result
    assert "case_number" in result
    assert result["status"] == "New"

    # Verify case was created (initial data has 5 cases)
    cases = db_with_test_data.get_all(Case)
    assert len(cases) == 6  # 5 initial + 1 new
    created_case = cases[-1]
    assert created_case.equipment_asset_id is None
    assert created_case.store_down is False
    assert created_case.incident_type == IncidentType.NOT_APPLICABLE


@pytest.mark.anyio
async def test_create_case_store_not_found(db_with_test_data):
    """Test creating a case with non-existent store."""
    tool = CreateCaseTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_test_data,
            {
                "store_number": "STR-99999999",
                "contact_employee_id": "EMP-00012345",
                "case_type": "Retail IT & POS",
                "priority": "Medium",
                "subject": "Test subject",
                "description": "Test description"
            }
        )

    assert "store" in str(exc_info.value).lower() and "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_create_case_contact_not_found(db_with_test_data):
    """Test creating a case with non-existent contact."""
    tool = CreateCaseTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_test_data,
            {
                "store_number": "STR-00001234",
                "contact_employee_id": "EMP-99999999",
                "case_type": "Retail IT & POS",
                "priority": "Medium",
                "subject": "Test subject",
                "description": "Test description"
            }
        )

    assert "contact" in str(exc_info.value).lower() and "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_create_case_asset_not_found(db_with_test_data):
    """Test creating a case with non-existent asset."""
    tool = CreateCaseTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_test_data,
            {
                "store_number": "STR-00001234",
                "contact_employee_id": "EMP-00012345",
                "case_type": "Facilities & Equipment",
                "priority": "High",
                "subject": "Test subject",
                "description": "Test description",
                "asset_id": "AST-99999999"
            }
        )

    assert ("asset" in str(exc_info.value).lower() or "invalid" in str(exc_info.value).lower())


@pytest.mark.anyio
async def test_create_multiple_cases_unique_ids(db_with_test_data):
    """Test that creating multiple cases generates unique IDs."""
    tool = CreateCaseTool()

    # Create first case
    result1 = await tool.run_with_validation(
        db_with_test_data,
        {
            "store_number": "STR-00001234",
            "contact_employee_id": "EMP-00012345",
            "case_type": "Retail IT & POS",
            "priority": "Low",
            "subject": "First case",
            "description": "First case description"
        }
    )

    # Create second case
    result2 = await tool.run_with_validation(
        db_with_test_data,
        {
            "store_number": "STR-00001234",
            "contact_employee_id": "EMP-00012345",
            "case_type": "Supply Chain & Inventory",
            "priority": "Medium",
            "subject": "Second case",
            "description": "Second case description"
        }
    )

    # Verify unique IDs
    assert result1["case_id"] != result2["case_id"]
    assert result1["case_number"] != result2["case_number"]

    # Verify both cases in database (5 initial + 2 new)
    cases = db_with_test_data.get_all(Case)
    assert len(cases) == 7
