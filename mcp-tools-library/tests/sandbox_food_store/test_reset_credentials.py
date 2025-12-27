"""Tests for reset_credentials tool."""

import os
import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import ResetCredentialsTool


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
async def test_reset_credentials_pos_system(db_with_data):
    tool = ResetCredentialsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "employee_id": "EMP-00012345",
            "system": "pos",
            "reason": "Cannot access POS system after new hire setup",
        },
    )

    assert result["success"] is True
    assert isinstance(result["temporary_password"], str)
    assert len(result["temporary_password"]) > 0
    assert result["expiration_hours"] == 24


@pytest.mark.anyio
async def test_reset_credentials_workday_system(db_with_data):
    tool = ResetCredentialsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "employee_id": "EMP-00012345",
            "system": "workday",
            "reason": "Forgot password",
        },
    )

    assert result["success"] is True
    assert isinstance(result["temporary_password"], str)
    assert result["expiration_hours"] == 24


@pytest.mark.anyio
async def test_reset_credentials_all_systems(db_with_data):
    tool = ResetCredentialsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "employee_id": "EMP-00012345",
            "system": "all",
            "reason": "Complete credential reset requested by manager",
        },
    )

    assert result["success"] is True
    assert isinstance(result["temporary_password"], str)
    assert result["expiration_hours"] == 24


@pytest.mark.anyio
async def test_reset_credentials_password_deterministic(db_with_data):
    tool = ResetCredentialsTool()

    result1 = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345", "system": "pos", "reason": "Test"},
    )
    result2 = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345", "system": "pos", "reason": "Test"},
    )

    assert result1["temporary_password"] == result2["temporary_password"]


@pytest.mark.anyio
async def test_reset_credentials_different_employees_passwords_can_differ(db_with_data):
    tool = ResetCredentialsTool()

    result1 = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345", "system": "pos", "reason": "Test"},
    )
    result2 = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00067890", "system": "pos", "reason": "Test"},
    )

    assert result1["temporary_password"] != result2["temporary_password"]


@pytest.mark.anyio
async def test_reset_credentials_employee_not_found(db_with_data):
    tool = ResetCredentialsTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"employee_id": "EMP-99999999", "system": "pos", "reason": "Test"},
        )

    assert "not found" in str(exc_info.value).lower()
    assert "EMP-99999999" in str(exc_info.value)


@pytest.mark.anyio
async def test_reset_credentials_invalid_system(db_with_data):
    tool = ResetCredentialsTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"employee_id": "EMP-00012345", "system": "invalid_system", "reason": "Test"},
        )

    assert "invalid" in str(exc_info.value).lower()
    assert "system" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_reset_credentials_missing_employee_id(db_with_data):
    tool = ResetCredentialsTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {"system": "pos", "reason": "Test"},
        )


@pytest.mark.anyio
async def test_reset_credentials_missing_system(db_with_data):
    tool = ResetCredentialsTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {"employee_id": "EMP-00012345", "reason": "Test"},
        )


@pytest.mark.anyio
async def test_reset_credentials_missing_reason(db_with_data):
    tool = ResetCredentialsTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {"employee_id": "EMP-00012345", "system": "pos"},
        )


@pytest.mark.anyio
async def test_reset_credentials_output_fields(db_with_data):
    tool = ResetCredentialsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"employee_id": "EMP-00012345", "system": "pos", "reason": "Test"},
    )

    assert "success" in result
    assert "temporary_password" in result
    assert "expiration_hours" in result
    assert isinstance(result["success"], bool)
    assert isinstance(result["temporary_password"], str)
    assert isinstance(result["expiration_hours"], int)