"""Tests for avature_get_items tool."""

import pytest
from mcp_tools_library.orch_consulting.avature.tools.avature_get_items import AvatureGetItems


@pytest.mark.anyio
async def test_avature_get_items_all_candidates(db_with_initial_data):
    """Test getting all candidates without filters."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates"}
    )
    
    assert "items" in result
    assert len(result["items"]) == 5  # We have 5 candidates in initial data


@pytest.mark.anyio
async def test_avature_get_items_filter_by_stage(db_with_initial_data):
    """Test filtering candidates by current_stage."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "filter": "currentStage eq 'Offer Extended'"
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 1
    assert result["items"][0]["candidate_id"] == "CAND-00002"
    assert result["items"][0]["current_stage"] == "Offer Extended"


@pytest.mark.anyio
async def test_avature_get_items_filter_by_recruiter(db_with_initial_data):
    """Test filtering candidates by assigned_recruiter_employee_id."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "filter": "assignedRecruiterEmployeeId eq 'EMP-00456'"
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 3  # CAND-00001, CAND-00002, CAND-00004


@pytest.mark.anyio
async def test_avature_get_items_filter_by_escalation(db_with_initial_data):
    """Test filtering candidates by escalation_flag."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "filter": "escalationFlag eq true"
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 1
    assert result["items"][0]["candidate_id"] == "CAND-00002"
    assert result["items"][0]["escalation_flag"] == True


@pytest.mark.anyio
async def test_avature_get_items_multiple_filters(db_with_initial_data):
    """Test filtering with multiple conditions (AND logic)."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "filter": "currentStage eq 'Offer Extended' and assignedRecruiterEmployeeId eq 'EMP-00456'"
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 1
    assert result["items"][0]["candidate_id"] == "CAND-00002"


@pytest.mark.anyio
async def test_avature_get_items_with_top(db_with_initial_data):
    """Test limiting number of returned items using top parameter."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "top": 2
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 2


@pytest.mark.anyio
async def test_avature_get_items_with_skip(db_with_initial_data):
    """Test skipping items for pagination."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "skip": 2,
            "top": 2
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 2


@pytest.mark.anyio
async def test_avature_get_items_with_select(db_with_initial_data):
    """Test selecting specific fields."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "select": "candidateId,firstName,lastName,currentStage",
            "top": 1
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 1
    # Selected fields should be present
    assert "candidate_id" in result["items"][0]
    assert "first_name" in result["items"][0]
    assert "last_name" in result["items"][0]
    assert "current_stage" in result["items"][0]


@pytest.mark.anyio
async def test_avature_get_items_with_orderby(db_with_initial_data):
    """Test ordering results."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "orderby": "candidateId desc"
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 5
    # Should be in descending order
    assert result["items"][0]["candidate_id"] > result["items"][1]["candidate_id"]


@pytest.mark.anyio
async def test_avature_get_items_empty_result(db_with_initial_data):
    """Test filter with no matching results."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "filter": "candidateId eq 'CAND-99999'"
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 0


@pytest.mark.anyio
async def test_avature_get_items_job_requisitions(db_with_initial_data):
    """Test getting job requisitions with filter."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "JobRequisitions",
            "filter": "status eq 'Open'"
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 3  # Three open requisitions
    for item in result["items"]:
        assert item["status"] == "Open"


@pytest.mark.anyio
async def test_avature_get_items_personal_info(db_with_initial_data):
    """Test getting candidate personal info."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "CandidatePersonalInfo"}
    )
    
    assert "items" in result
    assert len(result["items"]) == 5  # We have 5 personal info records


@pytest.mark.anyio
async def test_avature_get_items_invalid_table(db_with_initial_data):
    """Test error when table name is invalid."""
    tool = AvatureGetItems()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "InvalidTable"}
        )
    
    assert "invalid table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_avature_get_items_default_top(db_with_initial_data):
    """Test that default top is 100."""
    tool = AvatureGetItems()
    
    # Without top parameter, should default to 100
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Candidates"}
    )
    
    assert "items" in result
    # We have 5 items, all should be returned (less than default 100)
    assert len(result["items"]) == 5


@pytest.mark.anyio
async def test_avature_get_items_filter_by_requisition(db_with_initial_data):
    """Test filtering candidates by requisition_id."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "filter": "requisitionId eq 'REQ-2025-001'"
        }
    )
    
    assert "items" in result
    assert len(result["items"]) == 2  # CAND-00001 and CAND-00002
    for item in result["items"]:
        assert item["requisition_id"] == "REQ-2025-001"


@pytest.mark.anyio
async def test_avature_get_items_or_operator(db_with_initial_data):
    """Test filtering with OR operator."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "filter": "currentStage eq 'Offer Extended' or currentStage eq 'Manager Interview'"
        }
    )
    
    assert "items" in result
    assert len(result["items"]) >= 2  # At least CAND-00002 (Offer Extended) and CAND-00001 (Manager Interview)


@pytest.mark.anyio
async def test_avature_get_items_ne_operator(db_with_initial_data):
    """Test filtering with ne (not equal) operator."""
    tool = AvatureGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Candidates",
            "filter": "currentStage ne 'Rejected'"
        }
    )
    
    assert "items" in result
    # Should return all candidates except rejected ones
    for item in result["items"]:
        assert item["current_stage"] != "Rejected"


@pytest.mark.anyio
async def test_avature_get_items_invalid_filter(db_with_initial_data):
    """Test error when filter syntax is invalid."""
    tool = AvatureGetItems()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "Candidates",
                "filter": "invalid filter syntax"
            }
        )
    
    assert "invalid" in str(exc_info.value).lower()
