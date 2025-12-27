"""Tests for avature_update_item tool."""

import pytest
from mcp_tools_library.orch_consulting.avature.tools.avature_update_item import AvatureUpdateItem
from mcp_tools_library.orch_consulting.avature.tools.avature_get_item import AvatureGetItem


@pytest.mark.anyio
async def test_avature_update_item_candidate_stage(db_with_initial_data):
    """Test updating candidate current_stage."""
    tool = AvatureUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "id": "CAND-00001",
            "item": {"current_stage": "Offer Extended"}
        }
    )
    
    assert result["success"] == True
    
    # Verify update
    get_tool = AvatureGetItem()
    item = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates", "id": "CAND-00001"}
    )
    assert item["item"]["current_stage"] == "Offer Extended"


@pytest.mark.anyio
async def test_avature_update_item_escalation_flag(db_with_initial_data):
    """Test updating candidate escalation_flag."""
    tool = AvatureUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "id": "CAND-00001",
            "item": {"escalation_flag": True, "escalation_reason": "High priority"}
        }
    )
    
    assert result["success"] == True
    
    # Verify update
    get_tool = AvatureGetItem()
    item = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates", "id": "CAND-00001"}
    )
    assert item["item"]["escalation_flag"] == True
    assert item["item"]["escalation_reason"] == "High priority"


@pytest.mark.anyio
async def test_avature_update_item_confirmed_start_date(db_with_initial_data):
    """Test updating candidate confirmed_start_date."""
    tool = AvatureUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "id": "CAND-00002",
            "item": {"confirmed_start_date": "2026-02-01"}
        }
    )
    
    assert result["success"] == True
    
    # Verify update
    get_tool = AvatureGetItem()
    item = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates", "id": "CAND-00002"}
    )
    assert item["item"]["confirmed_start_date"] == "2026-02-01"


@pytest.mark.anyio
async def test_avature_update_item_multiple_fields(db_with_initial_data):
    """Test updating multiple fields at once."""
    tool = AvatureUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "id": "CAND-00001",
            "item": {
                "current_stage": "Offer Accepted",
                "confirmed_start_date": "2026-01-20",
                "escalation_flag": False
            }
        }
    )
    
    assert result["success"] == True
    
    # Verify all updates
    get_tool = AvatureGetItem()
    item = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates", "id": "CAND-00001"}
    )
    assert item["item"]["current_stage"] == "Offer Accepted"
    assert item["item"]["confirmed_start_date"] == "2026-01-20"
    assert item["item"]["escalation_flag"] == False


@pytest.mark.anyio
async def test_avature_update_item_job_requisition_status(db_with_initial_data):
    """Test updating job requisition status."""
    tool = AvatureUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "JobRequisitions",
            "id": "REQ-2025-001",
            "item": {"status": "Filled"}
        }
    )
    
    assert result["success"] == True
    
    # Verify update
    get_tool = AvatureGetItem()
    item = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "JobRequisitions", "id": "REQ-2025-001"}
    )
    assert item["item"]["status"] == "Filled"


@pytest.mark.anyio
async def test_avature_update_item_personal_info(db_with_initial_data):
    """Test updating candidate personal info."""
    tool = AvatureUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "CandidatePersonalInfo",
            "id": "CAND-00001",
            "item": {
                "email": "sarah.johnson.new@email.com",
                "phone": "+1-555-9999"
            }
        }
    )
    
    assert result["success"] == True
    
    # Verify update
    get_tool = AvatureGetItem()
    item = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "CandidatePersonalInfo", "id": "CAND-00001"}
    )
    assert item["item"]["email"] == "sarah.johnson.new@email.com"
    assert item["item"]["phone"] == "+1-555-9999"


@pytest.mark.anyio
async def test_avature_update_item_not_found(db_with_initial_data):
    """Test error when updating non-existent item."""
    tool = AvatureUpdateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "Candidates",
                "id": "CAND-99999",
                "item": {"current_stage": "Offer Extended"}
            }
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_avature_update_item_invalid_table(db_with_initial_data):
    """Test error when table name is invalid."""
    tool = AvatureUpdateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "InvalidTable",
                "id": "CAND-00001",
                "item": {"current_stage": "Offer Extended"}
            }
        )
    
    assert "invalid table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_avature_update_item_persists(db_with_initial_data):
    """Test that update persists (read after write)."""
    update_tool = AvatureUpdateItem()
    get_tool = AvatureGetItem()
    
    # Get original value
    item_before = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates", "id": "CAND-00004"}
    )
    original_stage = item_before["item"]["current_stage"]
    
    # Update
    await update_tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "id": "CAND-00004",
            "item": {"current_stage": "Offer Extended"}
        }
    )
    
    # Verify persistence
    item_after = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates", "id": "CAND-00004"}
    )
    assert item_after["item"]["current_stage"] == "Offer Extended"
    assert item_after["item"]["current_stage"] != original_stage
