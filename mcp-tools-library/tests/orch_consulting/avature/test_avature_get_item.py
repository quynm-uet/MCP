"""Tests for avature_get_item tool."""

import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.orch_consulting.avature.tools.avature_get_item import AvatureGetItem
from mcp_tools_library.orch_consulting.avature.models import (
    Candidate,
    CandidatePersonalInfo,
    JobRequisition,
    CurrentStage,
    RequisitionStatus,
    EmploymentType,
)


@pytest.mark.anyio
async def test_avature_get_item_candidate_success(db_with_initial_data):
    """Test successfully getting a candidate by ID."""
    tool = AvatureGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates", "id": "CAND-00001"}
    )
    
    assert "item" in result
    item = result["item"]
    assert item["candidate_id"] == "CAND-00001"
    assert item["first_name"] == "Sarah"
    assert item["last_name"] == "Johnson"


@pytest.mark.anyio
async def test_avature_get_item_job_requisition_success(db_with_initial_data):
    """Test successfully getting a job requisition by ID."""
    tool = AvatureGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "JobRequisitions", "id": "REQ-2025-001"}
    )
    
    assert "item" in result
    item = result["item"]
    assert item["requisition_id"] == "REQ-2025-001"
    assert item["job_title"] == "Senior Consultant"
    assert item["status"] == "Open"


@pytest.mark.anyio
async def test_avature_get_item_personal_info_success(db_with_initial_data):
    """Test successfully getting candidate personal info by ID."""
    tool = AvatureGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "CandidatePersonalInfo", "id": "CAND-00001"}
    )
    
    assert "item" in result
    item = result["item"]
    assert item["candidate_id"] == "CAND-00001"
    assert item["email"] == "sarah.johnson@email.com"
    assert item["phone"] == "+1-555-0101"


@pytest.mark.anyio
async def test_avature_get_item_not_found(db_with_initial_data):
    """Test error when item ID doesn't exist."""
    tool = AvatureGetItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "Candidates", "id": "CAND-99999"}
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_avature_get_item_invalid_table(db_with_initial_data):
    """Test error when table name is invalid."""
    tool = AvatureGetItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "InvalidTable", "id": "CAND-00001"}
        )
    
    assert "invalid table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_avature_get_item_candidate_all_fields(db_with_initial_data):
    """Test that all candidate fields are included."""
    tool = AvatureGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates", "id": "CAND-00002"}
    )
    
    item = result["item"]
    # Check all required fields
    assert "candidate_id" in item
    assert "first_name" in item
    assert "last_name" in item
    assert "requisition_id" in item
    assert "current_stage" in item
    assert "assigned_recruiter_employee_id" in item
    assert "hiring_manager_employee_id" in item
    assert "escalation_flag" in item
    
    # Verify specific values for CAND-00002
    assert item["candidate_id"] == "CAND-00002"
    assert item["first_name"] == "Michael"
    assert item["current_stage"] == "Offer Extended"
    assert item["escalation_flag"] == True
    assert item["escalation_reason"] == "Competitor offer"


@pytest.mark.anyio
async def test_avature_get_item_job_requisition_all_fields(db_with_initial_data):
    """Test that all job requisition fields are included."""
    tool = AvatureGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "JobRequisitions", "id": "REQ-2025-002"}
    )
    
    item = result["item"]
    # Check all required fields
    assert "requisition_id" in item
    assert "job_title" in item
    assert "status" in item
    assert "office_location" in item
    assert "base_salary" in item
    assert "employment_type" in item
    
    # Verify specific values
    assert item["job_title"] == "Manager"
    assert item["status"] == "Open"


@pytest.mark.anyio
async def test_avature_get_item_personal_info_all_fields(db_with_initial_data):
    """Test that all personal info fields are included."""
    tool = AvatureGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "CandidatePersonalInfo", "id": "CAND-00003"}
    )
    
    item = result["item"]
    # Check all fields
    assert "candidate_id" in item
    assert "email" in item
    assert "phone" in item
    assert "current_address" in item
    assert "address_city" in item
    assert "address_state" in item
    assert "address_zip" in item
