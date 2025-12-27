import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.jira.models import Ticket, User, TableName
from mcp_tools_library.internal_retail.jira.tools.get_item_tool import GetItemTool


@pytest.fixture(scope="function")
def real_db():
    """Prepare an in-memory DB with mock Ticket and User data."""
    db = InMemoryDatabase()
    db._store = {}

    tickets = [
        Ticket.model_validate({
            "ticket_id": "TCK-001",
            "project_key": "ITSM",
            "issue_type": "incident",
            "category": "Network/VPN",
            "summary": "VPN issue",
            "requester_id": "EMP-001",
            "priority": "P3",
            "status": "New"
        }),
        Ticket.model_validate({
            "ticket_id": "TCK-002",
            "project_key": "ITSM",
            "issue_type": "request",
            "category": "Access",
            "summary": "Request access to repo",
            "requester_id": "EMP-002",
            "priority": "P3",
            "status": "Open"
        })
    ]

    users = [
        User.model_validate({
            "user_id": "USR-001",
            "email": "alice@example.com",
            "display_name": "Alice Smith"
        }),
        User.model_validate({
            "user_id": "USR-002",
            "email": "bob@example.com",
            "display_name": "Bob Jones"
        })
    ]

    db._store[Ticket] = tickets
    db._store[User] = users
    db._stem_to_model_cls = {"ticket": Ticket, "user": User}
    return db


@pytest.fixture
def tested_tool():
    return GetItemTool()


@pytest.mark.anyio
class TestGetItemTool:

    async def test_get_ticket_by_id(self, tested_tool, real_db):
        """Should retrieve a single Ticket by its ID."""
        request = {"table": TableName.TICKETS, "id": "TCK-001"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        props = validated.item.dynamicProperties
        assert props["ticket_id"] == "TCK-001"
        assert props["status"] == "New"
        assert "summary" in props
        assert props["issue_type"] == "incident"

    async def test_get_user_by_id(self, tested_tool, real_db):
        """Should retrieve a single User by ID."""
        request = {"table": TableName.USERS, "id": "USR-002"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        props = validated.item.dynamicProperties
        assert props["user_id"] == "USR-002"
        assert props["display_name"] == "Bob Jones"

    async def test_select_fields(self, tested_tool, real_db):
        """Should return only selected fields."""
        request = {"table": TableName.TICKETS, "id": "TCK-002", "select": ["ticket_id", "status"]}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        props = validated.item.dynamicProperties
        assert set(props.keys()) == {"ticket_id", "status"}

    async def test_item_not_found_raises(self, tested_tool, real_db):
        """Should raise an error if item does not exist."""
        request = {"table": TableName.TICKETS, "id": "TCK-999"}
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    # Note: pickup_window fields are now in Fulfillment table, not Ticket
    # This test is removed as it's no longer relevant for Ticket model
