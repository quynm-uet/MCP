import pytest
from mcp_tools_library.internal_retail.servicenow.tools.get_tickets import GetTickets


@pytest.fixture
def tested_tool():
    return GetTickets()


@pytest.mark.anyio
class TestGetTickets:

    async def test_get_ticket_by_number(self, tested_tool, real_db):
        """Should retrieve ticket by number."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        assert isinstance(result["tickets"], list)
        assert len(result["tickets"]) == 1
        assert result["tickets"][0]["number"] == "INC0001001"

    async def test_get_ticket_by_sys_id(self, tested_tool, real_db):
        """Should retrieve ticket by sys_id."""
        request = {
            "type": "incident",
            "id": {"sys_id": "46f09e8a2ff72110dcbcf13c2799b694"}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        assert len(result["tickets"]) == 1
        assert result["tickets"][0]["sys_id"] == "46f09e8a2ff72110dcbcf13c2799b694"

    async def test_get_case_by_number(self, tested_tool, real_db):
        """Should retrieve case by number."""
        request = {
            "type": "case",
            "id": {"number": "CS0001001"}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        assert len(result["tickets"]) == 1
        assert result["tickets"][0]["number"] == "CS0001001"

    async def test_get_tickets_by_caller(self, tested_tool, real_db):
        """Should retrieve incidents by caller_id."""
        request = {
            "type": "incident",
            "criteria": {
                "caller_id": "a8f98bb0eb32010045e1a5115206fecb"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        assert len(result["tickets"]) >= 1
        for ticket in result["tickets"]:
            assert ticket["caller_id"] == "a8f98bb0eb32010045e1a5115206fecb"

    async def test_get_cases_by_contact(self, tested_tool, real_db):
        """Should retrieve cases by contact."""
        request = {
            "type": "case",
            "criteria": {
                "contact": "b8f98bb0eb32010045e1a5115206fecc"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        for ticket in result["tickets"]:
            assert ticket["contact"] == "b8f98bb0eb32010045e1a5115206fecc"

    async def test_get_tickets_by_state(self, tested_tool, real_db):
        """Should filter tickets by state."""
        request = {
            "type": "incident",
            "criteria": {
                "state": [1, 2]
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        for ticket in result["tickets"]:
            assert ticket["state"] in [1, 2]

    async def test_get_tickets_exclude_state(self, tested_tool, real_db):
        """Should exclude tickets by state."""
        request = {
            "type": "incident",
            "criteria": {
                "exclude_state": [7, 8]
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        for ticket in result["tickets"]:
            assert ticket["state"] not in [7, 8]

    async def test_get_tickets_with_limit(self, tested_tool, real_db):
        """Should respect limit parameter."""
        request = {
            "type": "incident",
            "criteria": {
                "limit": 1
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        assert len(result["tickets"]) <= 1

    async def test_get_ticket_not_found(self, tested_tool, real_db):
        """Should return empty array when ticket not found."""
        request = {
            "type": "incident",
            "id": {"number": "INC9999999"}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        assert len(result["tickets"]) == 0

    async def test_get_tickets_empty_criteria(self, tested_tool, real_db):
        """Should return tickets when no specific criteria provided."""
        request = {
            "type": "incident",
            "criteria": {}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "tickets" in result
        assert isinstance(result["tickets"], list)
