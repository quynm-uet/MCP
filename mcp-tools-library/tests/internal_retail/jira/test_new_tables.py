"""Tests for new Jira tables: Comments, Watchers, IssueLinks, Fulfillments, Attachments."""

import pytest
from datetime import datetime
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.jira.models import (
    Ticket, User, Comment, Watcher, IssueLink, Fulfillment, Attachment
)
from mcp_tools_library.internal_retail.jira.tools.create_item_tool import CreateItemTool
from mcp_tools_library.internal_retail.jira.tools.get_item_tool import GetItemTool
from mcp_tools_library.internal_retail.jira.tools.get_items_tool import GetItemsTool
from mcp_tools_library.internal_retail.jira.tools.update_item_tool import UpdateItemTool


@pytest.fixture(scope="function")
def real_db():
    """Prepare in-memory DB with all Jira tables and test data."""
    db = InMemoryDatabase()
    db._store = {}

    # Setup test tickets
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
        Ticket.model_validate({
            "ticket_id": "TCK-002",
            "project_key": "ITSM",
            "issue_type": "request",
            "category": "Access",
            "summary": "Request access",
            "requester_id": "EMP-002",
            "priority": "P3",
            "status": "Open"
        }),
    ]

    # Setup test users
    db._store[User] = [
        User.model_validate({
            "user_id": "USR-001",
            "email": "alice@example.com",
            "display_name": "Alice Smith"
        }),
        User.model_validate({
            "user_id": "USR-002",
            "email": "bob@example.com",
            "display_name": "Bob Jones"
        }),
    ]

    # Setup test comments
    db._store[Comment] = [
        Comment.model_validate({
            "comment_id": "CMT-001",
            "ticket_id": "TCK-001",
            "body": "Working on this",
            "author_id": "USR-001",
        }),
    ]

    # Setup test watchers
    db._store[Watcher] = [
        Watcher.model_validate({
            "id": "WAT-001",
            "ticket_id": "TCK-001",
            "user_id": "USR-001",
        }),
    ]

    # Setup test issue links
    db._store[IssueLink] = [
        IssueLink.model_validate({
            "id": "LNK-001",
            "ticket_id": "TCK-001",
            "linked_ticket_id": "TCK-002",
            "link_type": "relates",
        }),
    ]

    # Setup test fulfillments
    db._store[Fulfillment] = [
        Fulfillment.model_validate({
            "ticket_id": "TCK-001",
            "shipment_tracking": "TRACK-123",
            "assigned_device_id": "DEV-001",
        }),
    ]

    # Setup test attachments
    db._store[Attachment] = [
        Attachment.model_validate({
            "attachment_id": "ATT-001",
            "ticket_id": "TCK-001",
            "file_name": "screenshot.png",
            "url": "https://example.com/screenshot.png",
            "uploaded_by": "USR-001",
        }),
    ]

    db._stem_to_model_cls = {
        "ticket": Ticket,
        "user": User,
        "comment": Comment,
        "watcher": Watcher,
        "issue_link": IssueLink,
        "fulfillment": Fulfillment,
        "attachment": Attachment,
    }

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


@pytest.mark.anyio
class TestCommentsTable:
    """Tests for Comments table."""

    @pytest.fixture
    def create_tool(self):
        return CreateItemTool()

    @pytest.fixture
    def get_item_tool(self):
        return GetItemTool()

    @pytest.fixture
    def get_items_tool(self):
        return GetItemsTool()

    @pytest.fixture
    def update_tool(self):
        return UpdateItemTool()

    async def test_create_comment(self, create_tool, real_db):
        """Should create a new comment."""
        request = {
            "table": "Comments",
            "item": {
                "ticket_id": "TCK-002",
                "body": "New comment",
                "author_id": "USR-002"
            }
        }
        result = await create_tool.run_with_validation(real_db, request)
        assert result["id"].startswith("CMT-")
        comments = real_db._store[Comment]
        assert any(c.body == "New comment" for c in comments)

    async def test_get_comment_by_id(self, get_item_tool, real_db):
        """Should retrieve a comment by ID."""
        request = {"table": "Comments", "id": "CMT-001"}
        result = await get_item_tool.run_with_validation(real_db, request)
        props = result["item"]["dynamicProperties"]
        assert props["comment_id"] == "CMT-001"
        assert props["body"] == "Working on this"

    async def test_get_comments_by_ticket(self, get_items_tool, real_db):
        """Should filter comments by ticket_id."""
        request = {
            "table": "Comments",
            "filter": "ticket_id eq 'TCK-001'"
        }
        result = await get_items_tool.run_with_validation(real_db, request)
        assert len(result["items"]) == 1
        assert result["items"][0]["comment_id"] == "CMT-001"

    async def test_update_comment(self, update_tool, real_db):
        """Should update a comment."""
        request = {
            "table": "Comments",
            "id": "CMT-001",
            "item": {"body": "Updated comment"}
        }
        await update_tool.run_with_validation(real_db, request)
        comment = next(c for c in real_db._store[Comment] if c.comment_id == "CMT-001")
        assert comment.body == "Updated comment"


@pytest.mark.anyio
class TestWatchersTable:
    """Tests for Watchers table."""

    @pytest.fixture
    def create_tool(self):
        return CreateItemTool()

    @pytest.fixture
    def get_item_tool(self):
        return GetItemTool()

    @pytest.fixture
    def get_items_tool(self):
        return GetItemsTool()

    async def test_create_watcher(self, create_tool, real_db):
        """Should create a new watcher."""
        request = {
            "table": "Watchers",
            "item": {
                "ticket_id": "TCK-002",
                "user_id": "USR-002"
            }
        }
        result = await create_tool.run_with_validation(real_db, request)
        assert result["id"].startswith("WAT-")
        watchers = real_db._store[Watcher]
        assert any(w.ticket_id == "TCK-002" and w.user_id == "USR-002" for w in watchers)

    async def test_get_watcher_by_id(self, get_item_tool, real_db):
        """Should retrieve a watcher by ID."""
        request = {"table": "Watchers", "id": "WAT-001"}
        result = await get_item_tool.run_with_validation(real_db, request)
        props = result["item"]["dynamicProperties"]
        assert props["id"] == "WAT-001"
        assert props["ticket_id"] == "TCK-001"

    @pytest.fixture
    def get_items_tool(self):
        return GetItemsTool()

    async def test_get_watchers_by_ticket(self, get_items_tool, real_db):
        """Should filter watchers by ticket_id."""
        request = {
            "table": "Watchers",
            "filter": "ticket_id eq 'TCK-001'"
        }
        result = await get_items_tool.run_with_validation(real_db, request)
        assert len(result["items"]) == 1
        assert result["items"][0]["id"] == "WAT-001"


@pytest.mark.anyio
class TestIssueLinksTable:
    """Tests for IssueLinks table."""

    @pytest.fixture
    def create_tool(self):
        return CreateItemTool()

    @pytest.fixture
    def get_item_tool(self):
        return GetItemTool()

    @pytest.fixture
    def update_tool(self):
        return UpdateItemTool()

    async def test_create_issue_link(self, create_tool, real_db):
        """Should create a new issue link."""
        request = {
            "table": "IssueLinks",
            "item": {
                "ticket_id": "TCK-002",
                "linked_ticket_id": "TCK-001",
                "link_type": "blocks"
            }
        }
        result = await create_tool.run_with_validation(real_db, request)
        assert result["id"].startswith("LNK-")
        links = real_db._store[IssueLink]
        assert any(l.link_type == "blocks" for l in links)

    async def test_get_issue_link_by_id(self, get_item_tool, real_db):
        """Should retrieve an issue link by ID."""
        request = {"table": "IssueLinks", "id": "LNK-001"}
        result = await get_item_tool.run_with_validation(real_db, request)
        props = result["item"]["dynamicProperties"]
        assert props["id"] == "LNK-001"
        assert props["link_type"] == "relates"

    async def test_update_issue_link(self, update_tool, real_db):
        """Should update an issue link."""
        request = {
            "table": "IssueLinks",
            "id": "LNK-001",
            "item": {"link_type": "blocks"}
        }
        await update_tool.run_with_validation(real_db, request)
        link = next(l for l in real_db._store[IssueLink] if l.id == "LNK-001")
        assert link.link_type == "blocks"


@pytest.mark.anyio
class TestFulfillmentsTable:
    """Tests for Fulfillments table."""

    @pytest.fixture
    def create_tool(self):
        return CreateItemTool()

    @pytest.fixture
    def get_item_tool(self):
        return GetItemTool()

    @pytest.fixture
    def update_tool(self):
        return UpdateItemTool()

    async def test_create_fulfillment(self, create_tool, real_db):
        """Should create a new fulfillment."""
        request = {
            "table": "Fulfillments",
            "item": {
                "ticket_id": "TCK-002",
                "shipment_tracking": "TRACK-456",
                "assigned_device_id": "DEV-002"
            }
        }
        result = await create_tool.run_with_validation(real_db, request)
        assert result["id"] == "TCK-002"
        fulfillments = real_db._store[Fulfillment]
        assert any(f.shipment_tracking == "TRACK-456" for f in fulfillments)

    async def test_get_fulfillment_by_ticket_id(self, get_item_tool, real_db):
        """Should retrieve a fulfillment by ticket_id."""
        request = {"table": "Fulfillments", "id": "TCK-001"}
        result = await get_item_tool.run_with_validation(real_db, request)
        props = result["item"]["dynamicProperties"]
        assert props["ticket_id"] == "TCK-001"
        assert props["shipment_tracking"] == "TRACK-123"
        assert "pickup_window.start" not in props or props.get("pickup_window.start") is None

    async def test_update_fulfillment(self, update_tool, real_db):
        """Should update a fulfillment."""
        request = {
            "table": "Fulfillments",
            "id": "TCK-001",
            "item": {"shipment_tracking": "TRACK-UPDATED"}
        }
        await update_tool.run_with_validation(real_db, request)
        fulfillment = next(f for f in real_db._store[Fulfillment] if f.ticket_id == "TCK-001")
        assert fulfillment.shipment_tracking == "TRACK-UPDATED"


@pytest.mark.anyio
class TestAttachmentsTable:
    """Tests for Attachments table."""

    @pytest.fixture
    def create_tool(self):
        return CreateItemTool()

    @pytest.fixture
    def get_item_tool(self):
        return GetItemTool()

    @pytest.fixture
    def update_tool(self):
        return UpdateItemTool()

    async def test_create_attachment(self, create_tool, real_db):
        """Should create a new attachment."""
        request = {
            "table": "Attachments",
            "item": {
                "ticket_id": "TCK-002",
                "file_name": "document.pdf",
                "url": "https://example.com/document.pdf",
                "uploaded_by": "USR-002"
            }
        }
        result = await create_tool.run_with_validation(real_db, request)
        assert result["id"].startswith("ATT-")
        attachments = real_db._store[Attachment]
        assert any(a.file_name == "document.pdf" for a in attachments)

    async def test_get_attachment_by_id(self, get_item_tool, real_db):
        """Should retrieve an attachment by ID."""
        request = {"table": "Attachments", "id": "ATT-001"}
        result = await get_item_tool.run_with_validation(real_db, request)
        props = result["item"]["dynamicProperties"]
        assert props["attachment_id"] == "ATT-001"
        assert props["file_name"] == "screenshot.png"

    @pytest.fixture
    def get_items_tool(self):
        return GetItemsTool()

    async def test_get_attachments_by_ticket(self, get_items_tool, real_db):
        """Should filter attachments by ticket_id."""
        request = {
            "table": "Attachments",
            "filter": "ticket_id eq 'TCK-001'"
        }
        result = await get_items_tool.run_with_validation(real_db, request)
        assert len(result["items"]) == 1
        assert result["items"][0]["attachment_id"] == "ATT-001"

    async def test_update_attachment(self, update_tool, real_db):
        """Should update an attachment."""
        request = {
            "table": "Attachments",
            "id": "ATT-001",
            "item": {"file_name": "updated.png"}
        }
        await update_tool.run_with_validation(real_db, request)
        attachment = next(a for a in real_db._store[Attachment] if a.attachment_id == "ATT-001")
        assert attachment.file_name == "updated.png"

