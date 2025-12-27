import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.jira.models import (
    Ticket, User, Comment, Watcher, IssueLink, Fulfillment, Attachment
)
from mcp_tools_library.internal_retail.jira.tools.create_item_tool import CreateItemTool


@pytest.fixture(scope="function")
def real_db():
    """Prepare a simple in-memory DB with all Jira tables."""
    db = InMemoryDatabase()
    db._store = {}

    db._store[Ticket] = [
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
    ]

    db._store[User] = [
        User.model_validate({
            "user_id": "USR-001",
            "email": "bob@example.com",
            "display_name": "Bob Jones"
        })
    ]

    db._store[Comment] = []
    db._store[Watcher] = []
    db._store[IssueLink] = []
    db._store[Fulfillment] = []
    db._store[Attachment] = []

    db._model_cls_to_stem = {
        Ticket: "internal_retail_jira_ticket",
        User: "internal_retail_jira_user",
        Comment: "internal_retail_jira_comment",
        Watcher: "internal_retail_jira_watcher",
        IssueLink: "internal_retail_jira_issue_link",
        Fulfillment: "internal_retail_jira_fulfillment",
        Attachment: "internal_retail_jira_attachment",
    }

    return db


@pytest.fixture
def tested_tool():
    return CreateItemTool()


@pytest.mark.anyio
class TestCreateItemTool:

    async def test_create_ticket_success(self, tested_tool, real_db):
        """Should successfully create a new Ticket with a valid payload."""
        request = {
            "table": "Tickets",
            "item": {
                "issue_type": "request",
                "category": "Access",
                "summary": "Request access to repo",
                "requester_id": "EMP-002",
                "priority": "P3",
                "status": "Open"
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.id.startswith("TCK-")
        tickets = real_db._store[Ticket]
        assert any(t.summary == "Request access to repo" for t in tickets)

    async def test_create_user_success(self, tested_tool, real_db):
        """Should successfully create a new User with generated ID."""
        request = {
            "table": "Users",
            "item": {
                "email": "newuser@example.com",
                "display_name": "New User"
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.id.startswith("USR-")
        users = real_db._store[User]
        assert any(u.email == "newuser@example.com" for u in users)

    async def test_create_comment_success(self, tested_tool, real_db):
        """Should successfully create a new Comment."""
        request = {
            "table": "Comments",
            "item": {
                "ticket_id": "TCK-001",
                "body": "This is a test comment",
                "author_id": "USR-001"
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.id.startswith("CMT-")
        comments = real_db._store[Comment]
        assert any(c.body == "This is a test comment" for c in comments)

    async def test_create_fulfillment_success(self, tested_tool, real_db):
        """Should successfully create a new Fulfillment."""
        request = {
            "table": "Fulfillments",
            "item": {
                "ticket_id": "TCK-001",
                "shipment_tracking": "TRACK-123456",
                "assigned_device_id": "DEV-001"
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.id == "TCK-001"
        fulfillments = real_db._store[Fulfillment]
        assert any(f.shipment_tracking == "TRACK-123456" for f in fulfillments)

    async def test_create_attachment_success(self, tested_tool, real_db):
        """Should successfully create a new Attachment."""
        request = {
            "table": "Attachments",
            "item": {
                "ticket_id": "TCK-001",
                "file_name": "test.pdf",
                "url": "https://example.com/test.pdf",
                "uploaded_by": "USR-001"
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.id.startswith("ATT-")
        attachments = real_db._store[Attachment]
        assert any(a.file_name == "test.pdf" for a in attachments)

    async def test_invalid_enum_value_raises(self, tested_tool, real_db):
        """Should reject invalid enum values for Ticket fields."""
        request = {
            "table": "Tickets",
            "item": {
                "issue_type": "invalid_type",
                "category": "Access",
                "summary": "Broken enum test",
                "priority": "P3"
            }
        }

        with pytest.raises(Tool.ExecutionError, match="Invalid value|Input validation failed|Input should be"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_unknown_table_raises(self, tested_tool, real_db):
        """Should raise ExecutionError if table name is invalid."""
        request = {
            "table": "Nonexistent",
            "item": {"foo": "bar"}
        }

        with pytest.raises(Tool.ExecutionError, match="Unknown table|Input validation failed|Input should be"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_auto_increment_id_generation(self, tested_tool, real_db):
        """Should generate next sequential ID when similar IDs exist."""
        existing_ids = {t.ticket_id for t in real_db._store[Ticket]}
        assert "TCK-001" in existing_ids

        request = {
            "table": "Tickets",
            "item": {
                "issue_type": "change",
                "category": "MFA",
                "summary": "Reset MFA",
                "requester_id": "EMP-002",
                "priority": "P3",
                "status": "New"
            }
        }

        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.id == "TCK-002"
        assert any(t.summary == "Reset MFA" for t in real_db._store[Ticket])

    async def test_validation_failure_on_model_construction(self, tested_tool, real_db):
        """Should raise ExecutionError if model validation fails during creation."""
        # Test with invalid enum value that should fail validation
        request = {
            "table": "Tickets",
            "item": {
                "issue_type": "invalid_type",  # Invalid enum value
                "category": "Hardware",
                "summary": "Should fail",
                "priority": "P3",
            },
        }

        with pytest.raises(Tool.ExecutionError, match="Invalid value|Validation failed|Input validation failed|Input should be"):
            await tested_tool.run_with_validation(real_db, request)
