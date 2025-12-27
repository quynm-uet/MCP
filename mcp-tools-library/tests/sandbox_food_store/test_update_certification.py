"""Tests for update_certification tool."""

import os
import pytest
from datetime import datetime
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store import (
    Certification,
    CertificationType,
    CertificationStatus,
)
from mcp_tools_library.sandbox_food_store.tools import UpdateCertificationTool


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
async def test_update_certification_status_only(db_with_data):
    """Test updating only the certification status."""
    tool = UpdateCertificationTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {
            "employee_id": "EMP-00012345",
            "certification_type": "food_handler",
            "status": "expiring_soon"
        }
    )
    
    assert result["success"] is True
    
    # Verify the certification was updated
    cert = db_with_data.get_by_id(Certification, "CERT-00000001")
    assert cert.status == CertificationStatus.EXPIRING_SOON
    assert cert.expiration_date == datetime(2025, 1, 15)  # Should remain unchanged


@pytest.mark.anyio
async def test_update_certification_status_and_expiration_date(db_with_data):
    """Test updating both status and expiration date."""
    tool = UpdateCertificationTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {
            "employee_id": "EMP-00012345",
            "certification_type": "food_handler",
            "status": "active",
            "expiration_date": "2026-12-05"
        }
    )
    
    assert result["success"] is True
    
    # Verify both fields were updated
    cert = db_with_data.get_by_id(Certification, "CERT-00000001")
    assert cert.status == CertificationStatus.ACTIVE
    assert cert.expiration_date == datetime(2026, 12, 5)


@pytest.mark.anyio
async def test_update_certification_renew_expired(db_with_data):
    """Test renewing an expired certification."""
    tool = UpdateCertificationTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {
            "employee_id": "EMP-00055555",
            "certification_type": "first_aid",
            "status": "active",
            "expiration_date": "2027-09-15"
        }
    )
    
    assert result["success"] is True
    
    # Verify certification was renewed
    cert = db_with_data.get_by_id(Certification, "CERT-00000005")
    assert cert.status == CertificationStatus.ACTIVE
    assert cert.expiration_date == datetime(2027, 9, 15)


@pytest.mark.anyio
async def test_update_certification_mark_expired(db_with_data):
    """Test marking an expiring_soon certification as expired."""
    tool = UpdateCertificationTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {
            "employee_id": "EMP-00067890",
            "certification_type": "food_handler",
            "status": "expired"
        }
    )
    
    assert result["success"] is True
    
    # Verify certification was marked expired
    cert = db_with_data.get_by_id(Certification, "CERT-00000003")
    assert cert.status == CertificationStatus.EXPIRED


@pytest.mark.anyio
async def test_update_certification_employee_not_found(db_with_data):
    """Test updating certification for non-existent employee."""
    tool = UpdateCertificationTool()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "employee_id": "EMP-99999999",
                "certification_type": "food_handler",
                "status": "active"
            }
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_update_certification_type_not_found(db_with_data):
    """Test updating non-existent certification type for an employee."""
    tool = UpdateCertificationTool()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "employee_id": "EMP-00012345",
                "certification_type": "shift_lead",
                "status": "active"
            }
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_update_certification_missing_employee_id(db_with_data):
    """Test error when employee_id is missing."""
    tool = UpdateCertificationTool()
    
    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "certification_type": "food_handler",
                "status": "active"
            }
        )


@pytest.mark.anyio
async def test_update_certification_missing_certification_type(db_with_data):
    """Test error when certification_type is missing."""
    tool = UpdateCertificationTool()
    
    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "employee_id": "EMP-00012345",
                "status": "active"
            }
        )


@pytest.mark.anyio
async def test_update_certification_missing_status(db_with_data):
    """Test error when status is missing."""
    tool = UpdateCertificationTool()
    
    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "employee_id": "EMP-00012345",
                "certification_type": "food_handler"
            }
        )


