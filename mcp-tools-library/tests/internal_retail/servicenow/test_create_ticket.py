import pytest
from mcp_tools_library.internal_retail.servicenow.tools.create_ticket import CreateTicket
from mcp_tools_library.internal_retail.servicenow.models import Incident, Case


@pytest.fixture
def tested_tool():
    return CreateTicket()


@pytest.mark.anyio
class TestCreateTicket:

    async def test_create_incident_success(self, tested_tool, real_db):
        """Should create a new incident with auto-generated fields."""
        request = {
            "type": "incident",
            "fields": {
                "caller_id": "a8f98bb0eb32010045e1a5115206fecb",
                "short_description": "Laptop battery not charging",
                "description": "The battery indicator shows not charging",
                "impact": 2,
                "urgency": 2,
                "category": "hardware"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "ticket" in result
        ticket = result["ticket"]
        
        # Check auto-generated fields
        assert "sys_id" in ticket
        assert "number" in ticket
        assert ticket["number"].startswith("INC")
        assert "opened_at" in ticket
        assert "opened_by" in ticket
        
        # Check provided fields
        assert ticket["short_description"] == "Laptop battery not charging"
        assert ticket["caller_id"] == "a8f98bb0eb32010045e1a5115206fecb"
        assert ticket["impact"] == 2
        assert ticket["urgency"] == 2
        assert ticket["category"] == "hardware"
        
        # Check calculated priority
        assert ticket["priority"] == 3  # Medium impact + Medium urgency = Moderate
        assert ticket["state"] == 1  # NEW

    async def test_create_case_success(self, tested_tool, real_db):
        """Should create a new case with auto-generated fields."""
        request = {
            "type": "case",
            "fields": {
                "contact": "b8f98bb0eb32010045e1a5115206fecc",
                "account": "81ffd7d70a0a0b6400a0c1e8272dcb80",
                "short_description": "Product not received",
                "description": "Order placed 2 weeks ago but not received",
                "priority": 2,
                "category": "shipping"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "ticket" in result
        ticket = result["ticket"]
        
        # Check auto-generated fields
        assert "sys_id" in ticket
        assert "number" in ticket
        assert ticket["number"].startswith("CS")
        assert "opened_at" in ticket
        
        # Check provided fields
        assert ticket["short_description"] == "Product not received"
        assert ticket["contact"] == "b8f98bb0eb32010045e1a5115206fecc"
        assert ticket["account"] == "81ffd7d70a0a0b6400a0c1e8272dcb80"
        assert ticket["priority"] == 2
        assert ticket["category"] == "shipping"
        assert ticket["state"] == 1  # NEW

    async def test_create_incident_with_defaults(self, tested_tool, real_db):
        """Should create incident with default impact and urgency."""
        request = {
            "type": "incident",
            "fields": {
                "caller_id": "a8f98bb0eb32010045e1a5115206fecb",
                "short_description": "Password reset request"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        ticket = result["ticket"]
        assert ticket["impact"] == 3  # Default low
        assert ticket["urgency"] == 3  # Default low
        assert ticket["priority"] == 4  # Low impact + Low urgency = Low

    async def test_create_incident_priority_calculation(self, tested_tool, real_db):
        """Should calculate priority correctly based on impact and urgency."""
        # High impact, High urgency = Critical (1)
        request = {
            "type": "incident",
            "fields": {
                "caller_id": "a8f98bb0eb32010045e1a5115206fecb",
                "short_description": "System outage",
                "impact": 1,
                "urgency": 1
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        assert result["ticket"]["priority"] == 1  # Critical

    async def test_create_incident_with_custom_fields(self, tested_tool, real_db):
        """Should accept custom u_* fields."""
        request = {
            "type": "incident",
            "fields": {
                "caller_id": "a8f98bb0eb32010045e1a5115206fecb",
                "short_description": "Custom field test",
                "u_custom_field": "custom_value"
            }
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        ticket = result["ticket"]
        assert "u_custom_field" in ticket
        assert ticket["u_custom_field"] == "custom_value"

    async def test_create_incident_incremental_numbering(self, tested_tool, real_db):
        """Should generate incremental ticket numbers."""
        # Create first ticket
        request1 = {
            "type": "incident",
            "fields": {
                "caller_id": "a8f98bb0eb32010045e1a5115206fecb",
                "short_description": "First ticket"
            }
        }
        result1 = await tested_tool.run_with_validation(real_db, request1)
        number1 = result1["ticket"]["number"]
        
        # Create second ticket
        request2 = {
            "type": "incident",
            "fields": {
                "caller_id": "a8f98bb0eb32010045e1a5115206fecb",
                "short_description": "Second ticket"
            }
        }
        result2 = await tested_tool.run_with_validation(real_db, request2)
        number2 = result2["ticket"]["number"]
        
        # Extract numbers and verify increment
        num1 = int(number1.replace("INC", ""))
        num2 = int(number2.replace("INC", ""))
        assert num2 > num1
