import pytest
from mcp_tools_library.internal_retail.jira.models import Ticket, User
from mcp_tools_library.internal_retail.jira.tools.update_item_tool import UpdateItemTool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool


@pytest.fixture(scope="function")
def real_db():
    """Prepare in-memory Jira mock DB with Ticket and User tables."""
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

    db._model_cls_to_stem = {
        Ticket: "internal_retail_jira_ticket",
        User: "internal_retail_jira_user",
    }
    return db


@pytest.fixture
def tested_tool():
    return UpdateItemTool()


@pytest.mark.anyio
class TestUpdateItemTool:

    async def test_update_ticket_success_by_id(self, tested_tool, real_db):
        """Should update ticket status successfully when ID provided."""
        request = {
            "table": "Tickets",
            "id": "TCK-001",
            "item": {"status": "In Progress"}
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert isinstance(validated.result, list)
        updated_ticket = next(t for t in real_db._store[Ticket] if t.ticket_id == "TCK-001")
        assert updated_ticket.status == "In Progress"

    async def test_update_ticket_success_by_filter(self, tested_tool, real_db):
        """Should update ticket using filter with ticket_id."""
        request = {
            "table": "Tickets",
            "filter": {"ticket_id": "TCK-002"},
            "item": {"status": "Logged"}
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.result == []
        updated = next(t for t in real_db._store[Ticket] if t.ticket_id == "TCK-002")
        assert updated.status == "Logged"

    async def test_update_user_success(self, tested_tool, real_db):
        """Should update user display name."""
        request = {
            "table": "Users",
            "id": "USR-001",
            "item": {"display_name": "Alice Updated"}
        }

        await tested_tool.run_with_validation(real_db, request)
        updated_user = next(u for u in real_db._store[User] if u.user_id == "USR-001")
        assert updated_user.display_name == "Alice Updated"

    async def test_missing_id_and_filter_raises(self, tested_tool, real_db):
        """Should raise error if both id and filter are missing."""
        request = {
            "table": "Tickets",
            "item": {"status": "In Progress"}
        }
        with pytest.raises(Tool.ExecutionError, match="Either 'id' or 'filter'|Input validation failed"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_item_not_found_raises(self, tested_tool, real_db):
        """Should raise if ID does not exist."""
        request = {
            "table": "Tickets",
            "id": "TCK-999",
            "item": {"status": "In Progress"}
        }
        with pytest.raises(Tool.ExecutionError, match="not found|Input validation failed"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_unknown_table_raises(self, tested_tool, real_db):
        """Should raise if unknown table is passed."""
        request = {
            "table": "SomethingElse",
            "id": "ABC-123",
            "item": {"field": "value"}
        }
        with pytest.raises(Tool.ExecutionError, match="Unknown table|Input validation failed|Input should be"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_validation_failure(self, tested_tool, real_db):
        """Should raise validation error when enum value is invalid."""
        request = {
            "table": "Tickets",
            "id": "TCK-001",
            "item": {"priority": "INVALID_PRIORITY"}
        }

        with pytest.raises(Tool.ExecutionError, match="Validation failed|Input validation failed|Input should be"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_update_with_none_values_ignored(self, tested_tool, real_db):
        """Test that None values in item are ignored and don't cause validation errors."""
        # Arrange - get original ticket data
        original_ticket = next(t for t in real_db._store[Ticket] if t.ticket_id == "TCK-001")
        original_summary = original_ticket.summary
        original_priority = original_ticket.priority

        request = {
            "table": "Tickets",
            "id": "TCK-001",
            "item": {
                "summary": None,
                "priority": None,
                "status": "In Progress",  # This field should be updated
            }
        }

        # Act
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        # Assert
        assert validated.result == []
        updated_ticket = next(t for t in real_db._store[Ticket] if t.ticket_id == "TCK-001")
        # Fields with None values should remain unchanged
        assert updated_ticket.summary == original_summary
        assert updated_ticket.priority == original_priority
        # Only status should be updated
        assert updated_ticket.status == "In Progress"

    async def test_update_with_all_none_values(self, tested_tool, real_db):
        """Test that update succeeds when all fields are None (no-op update)."""
        # Arrange - get original ticket data
        original_ticket = next(t for t in real_db._store[Ticket] if t.ticket_id == "TCK-001")
        original_status = original_ticket.status

        request = {
            "table": "Tickets",
            "id": "TCK-001",
            "item": {
                "summary": None,
                "priority": None,
                "status": None,
            }
        }

        # Act
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        # Assert - ticket should remain unchanged
        assert validated.result == []
        updated_ticket = next(t for t in real_db._store[Ticket] if t.ticket_id == "TCK-001")
        assert updated_ticket.status == original_status
