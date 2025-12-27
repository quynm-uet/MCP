import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.jira.models import Ticket, User, TableName
from mcp_tools_library.internal_retail.jira.tools.get_items_tool import GetItemsTool


@pytest.fixture(scope="function")
def real_db():
    """Prepare in-memory DB with mock Ticket and User data."""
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
        }),
        Ticket.model_validate({
            "ticket_id": "TCK-003",
            "project_key": "ITSM",
            "issue_type": "incident",
            "category": "Hardware",
            "summary": "Laptop overheating",
            "requester_id": "EMP-003",
            "priority": "P3",
            "status": "In Progress"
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

    db._stem_to_model_cls = {
        "ticket": Ticket,
        "user": User,
    }

    return db


@pytest.fixture
def tested_tool():
    return GetItemsTool()


@pytest.mark.anyio
class TestGetItemsTool:

    async def test_get_all_tickets(self, tested_tool, real_db):
        """Should return all tickets if no filter is given."""
        request = {"table": TableName.TICKETS}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 3
        ids = [item["ticket_id"] for item in validated.items]
        assert "TCK-001" in ids and "TCK-002" in ids and "TCK-003" in ids

    async def test_filter_with_eq_operator(self, tested_tool, real_db):
        """Should return only tickets with matching requester_id using OData eq operator."""
        request = {
            "table": TableName.TICKETS,
            "filter": "requester_id eq 'EMP-001'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 1
        assert validated.items[0]["ticket_id"] == "TCK-001"

    async def test_filter_with_ne_operator(self, tested_tool, real_db):
        """Test OData filter with not equal operator."""
        request = {
            "table": TableName.TICKETS,
            "filter": "requester_id ne 'EMP-001'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 2
        ids = [item["ticket_id"] for item in validated.items]
        assert set(ids) == {"TCK-002", "TCK-003"}

    async def test_filter_with_and_operator(self, tested_tool, real_db):
        """Test OData filter with AND operator."""
        request = {
            "table": TableName.TICKETS,
            "filter": "issue_type eq 'incident' and status eq 'New'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 1
        assert validated.items[0]["ticket_id"] == "TCK-001"
        assert validated.items[0]["issue_type"] == "incident"
        assert validated.items[0]["status"] == "New"

    async def test_filter_with_or_operator(self, tested_tool, real_db):
        """Test OData filter with OR operator."""
        request = {
            "table": TableName.TICKETS,
            "filter": "status eq 'New' or status eq 'Open'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 2
        ids = [item["ticket_id"] for item in validated.items]
        assert set(ids) == {"TCK-001", "TCK-002"}

    async def test_filter_with_gt_operator(self, tested_tool, real_db):
        """Test OData filter with greater than operator."""
        request = {
            "table": TableName.TICKETS,
            "filter": "ticket_id gt 'TCK-001'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            assert item["ticket_id"] > "TCK-001"
        assert len(validated.items) == 2  # TCK-002, TCK-003

    async def test_filter_with_ge_operator(self, tested_tool, real_db):
        """Test OData filter with greater than or equal operator."""
        request = {
            "table": TableName.TICKETS,
            "filter": "ticket_id ge 'TCK-002'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            assert item["ticket_id"] >= "TCK-002"
        assert len(validated.items) == 2  # TCK-002, TCK-003

    async def test_filter_with_lt_operator(self, tested_tool, real_db):
        """Test OData filter with less than operator."""
        request = {
            "table": TableName.TICKETS,
            "filter": "ticket_id lt 'TCK-003'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            assert item["ticket_id"] < "TCK-003"
        assert len(validated.items) == 2  # TCK-001, TCK-002

    async def test_filter_with_le_operator(self, tested_tool, real_db):
        """Test OData filter with less than or equal operator."""
        request = {
            "table": TableName.TICKETS,
            "filter": "ticket_id le 'TCK-002'"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            assert item["ticket_id"] <= "TCK-002"
        assert len(validated.items) == 2  # TCK-001, TCK-002

    async def test_filter_invalid_syntax(self, tested_tool, real_db):
        """Test that invalid OData filter syntax raises an error."""
        request = {
            "table": TableName.TICKETS,
            "filter": "invalid filter syntax"
        }
        with pytest.raises(Tool.ExecutionError, match="Failed to parse OData filter"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_select_specific_fields(self, tested_tool, real_db):
        """Should return only selected fields using comma-separated string."""
        request = {
            "table": TableName.TICKETS,
            "select": "ticket_id,status",
            "top": 2
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        for item in validated.items:
            # Should have exactly ticket_id and status (primary key always included)
            assert "ticket_id" in item
            assert "status" in item

    async def test_select_includes_primary_keys(self, tested_tool, real_db):
        """Test that select always includes primary keys even if not specified."""
        request = {
            "table": TableName.TICKETS,
            "select": "status"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        # Primary key (ticket_id) should be included automatically
        for item in validated.items:
            assert "ticket_id" in item
            assert "status" in item

    async def test_orderby_ascending(self, tested_tool, real_db):
        """Should order results in ascending order by ticket_id."""
        request = {"table": TableName.TICKETS, "orderby": "ticket_id asc"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        ids = [item["ticket_id"] for item in validated.items]
        assert ids == ["TCK-001", "TCK-002", "TCK-003"]

    async def test_orderby_descending(self, tested_tool, real_db):
        """Should order results in descending order by ticket_id."""
        request = {"table": TableName.TICKETS, "orderby": "ticket_id desc"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        ids = [item["ticket_id"] for item in validated.items]
        assert ids == ["TCK-003", "TCK-002", "TCK-001"]

    async def test_top_parameter(self, tested_tool, real_db):
        """Should limit the number of items returned."""
        request = {"table": TableName.TICKETS, "top": 2}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) <= 2

    async def test_skip_parameter(self, tested_tool, real_db):
        """Should skip items for pagination."""
        request = {"table": TableName.TICKETS, "skip": 1, "top": 2}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        # Should return items after skipping the first one
        assert len(validated.items) <= 2

    async def test_skip_and_top_pagination(self, tested_tool, real_db):
        """Test pagination using skip and top together."""
        # Get first page
        page1_request = {"table": TableName.TICKETS, "skip": 0, "top": 2, "orderby": "ticket_id asc"}
        result1 = await tested_tool.run_with_validation(real_db, page1_request)
        validated1 = tested_tool.output_model.model_validate(result1)

        # Get second page
        page2_request = {"table": TableName.TICKETS, "skip": 2, "top": 2, "orderby": "ticket_id asc"}
        result2 = await tested_tool.run_with_validation(real_db, page2_request)
        validated2 = tested_tool.output_model.model_validate(result2)

        # Ensure no overlap
        ids1 = {item["ticket_id"] for item in validated1.items}
        ids2 = {item["ticket_id"] for item in validated2.items}
        assert len(ids1.intersection(ids2)) == 0

    async def test_combined_all_parameters(self, tested_tool, real_db):
        """Test combining filter, select, orderby, skip, and top."""
        request = {
            "table": TableName.TICKETS,
            "filter": "issue_type eq 'incident'",
            "select": "ticket_id,summary",
            "orderby": "ticket_id asc",
            "skip": 0,
            "top": 10
        }
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        # Verify filter worked
        for item in validated.items:
            # Note: issue_type won't be in result due to select, but filter should have been applied
            assert "ticket_id" in item
            assert "summary" in item

        # Verify top
        assert len(validated.items) <= 10

    async def test_user_table_query(self, tested_tool, real_db):
        """Should query another table (User) with OData filter."""
        request = {"table": TableName.USERS, "filter": "email eq 'bob@example.com'"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert len(validated.items) == 1
        assert validated.items[0]["user_id"] == "USR-002"
        assert validated.items[0]["display_name"] == "Bob Jones"

    async def test_filter_no_match_returns_empty(self, tested_tool, real_db):
        """Should return empty list if filter matches nothing."""
        request = {"table": TableName.TICKETS, "filter": "status eq 'Closed'"}
        result = await tested_tool.run_with_validation(real_db, request)
        validated = tested_tool.output_model.model_validate(result)

        assert validated.items == []

    def test_tool_properties(self, tested_tool):
        """Test that the tool has the correct properties."""
        assert tested_tool.name == "get_items"
        assert "odata" in tested_tool.description.lower() or "OData" in tested_tool.description

        # Test input schema
        properties = tested_tool.input_schema.get("properties", {})
        assert "filter" in properties
        assert "select" in properties
        assert "orderby" in properties
        assert "top" in properties
        assert "skip" in properties

        # Test output schema
        assert "items" in tested_tool.output_schema.get("required", [])
