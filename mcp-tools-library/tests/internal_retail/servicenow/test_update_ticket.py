import pytest
from mcp_tools_library.internal_retail.servicenow.tools.update_ticket import UpdateTicket


@pytest.fixture
def tested_tool():
    return UpdateTicket()


@pytest.mark.anyio
class TestUpdateTicket:

    async def test_update_incident_by_number(self, tested_tool, real_db):
        """Should update incident by ticket number."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "fields": {
                "state": 2,
                "assigned_to": "a8f98bb0eb32010045e1a5115206fecb"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "ticket" in result
        ticket = result["ticket"]
        assert ticket["number"] == "INC0001001"
        assert ticket["state"] == 2
        assert ticket["assigned_to"] == "a8f98bb0eb32010045e1a5115206fecb"

    async def test_update_incident_by_sys_id(self, tested_tool, real_db):
        """Should update incident by sys_id."""
        request = {
            "type": "incident",
            "id": {"sys_id": "46f09e8a2ff72110dcbcf13c2799b694"},
            "fields": {
                "priority": 2
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        ticket = result["ticket"]
        assert ticket["sys_id"] == "46f09e8a2ff72110dcbcf13c2799b694"
        assert ticket["priority"] == 2

    async def test_update_incident_resolve(self, tested_tool, real_db):
        """Should resolve incident with close_notes."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "fields": {
                "state": 6,
                "close_notes": "VPN credentials reset successfully",
                "close_code": "Solved (Permanently)"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        ticket = result["ticket"]
        assert ticket["state"] == 6
        assert ticket["close_notes"] == "VPN credentials reset successfully"
        assert ticket["close_code"] == "Solved (Permanently)"
        assert "resolved_at" in ticket
        assert ticket["resolved_at"] is not None

    async def test_update_incident_close(self, tested_tool, real_db):
        """Should close incident with close_notes."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "fields": {
                "state": 7,
                "close_notes": "Closed after verification",
                "close_code": "Solved (Permanently)"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        ticket = result["ticket"]
        assert ticket["state"] == 7
        assert "closed_at" in ticket
        assert ticket["closed_at"] is not None

    async def test_update_incident_priority_recalculation(self, tested_tool, real_db):
        """Should recalculate priority when impact or urgency changes."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "fields": {
                "impact": 1,
                "urgency": 1
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        ticket = result["ticket"]
        assert ticket["impact"] == 1
        assert ticket["urgency"] == 1
        assert ticket["priority"] == 1  # High impact + High urgency = Critical

    async def test_update_with_comment(self, tested_tool, real_db):
        """Should add public comment to ticket."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "journal": {
                "comment": "Please provide more details about the issue"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        ticket = result["ticket"]
        assert "comments" in ticket
        assert ticket["comments"] is not None
        assert len(ticket["comments"]) > 0
        assert ticket["comments"][-1]["text"] == "Please provide more details about the issue"

    async def test_update_with_work_note(self, tested_tool, real_db):
        """Should add internal work note to ticket."""
        request = {
            "type": "incident",
            "id": {"number": "INC0001001"},
            "journal": {
                "work_note": "Investigated in Active Directory"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        ticket = result["ticket"]
        assert "work_notes" in ticket
        assert ticket["work_notes"] is not None
        assert len(ticket["work_notes"]) > 0
        assert ticket["work_notes"][-1]["text"] == "Investigated in Active Directory"

    async def test_update_case_by_number(self, tested_tool, real_db):
        """Should update case by ticket number."""
        request = {
            "type": "case",
            "id": {"number": "CS0001001"},
            "fields": {
                "state": 10,
                "priority": 2
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        ticket = result["ticket"]
        assert ticket["number"] == "CS0001001"
        assert ticket["state"] == 10
        assert ticket["priority"] == 2
