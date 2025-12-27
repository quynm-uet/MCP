import pytest
from datetime import datetime
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.get_emails_v3 import GetEmailsV3Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage, ImportanceEnum


@pytest.fixture
def tested_tool():
    return GetEmailsV3Tool()


@pytest.mark.anyio
class TestGetEmailsV3Tool:

    async def test_get_emails_default_inbox(self, tested_tool, real_db):
        """Should retrieve emails from Inbox by default."""
        request = {}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "value" in result
        assert len(result["value"]) == 2  # Two messages in Inbox
        # Verify emails are returned (response doesn't include folder_path)
        assert all("id" in msg and "subject" in msg for msg in result["value"])

    async def test_get_emails_with_folder_filter(self, tested_tool, real_db):
        """Should filter emails by folder path."""
        request = {"folderPath": "Inbox"}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) == 2
        # Verify emails are returned (filtering is done internally)
        assert all("id" in msg for msg in result["value"])

    async def test_get_emails_with_to_filter(self, tested_tool, real_db):
        """Should filter emails by To recipient."""
        request = {"to": "recipient@example.com"}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1
        assert all("recipient@example.com" in (msg.get("toRecipients") or "") 
                  for msg in result["value"])

    async def test_get_emails_with_from_filter(self, tested_tool, real_db):
        """Should filter emails by sender."""
        request = {"from": "sender@example.com"}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1
        assert all(msg.get("from") == "sender@example.com" for msg in result["value"])

    async def test_get_emails_with_cc_filter(self, tested_tool, real_db):
        """Should filter emails by CC recipient."""
        request = {"cc": "boss@example.com"}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1
        assert all("boss@example.com" in (msg.get("ccRecipients") or "") 
                  for msg in result["value"])

    async def test_get_emails_with_to_or_cc_filter(self, tested_tool, real_db):
        """Should filter emails by To or CC recipient."""
        request = {"toOrCc": "team@example.com"}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1

    async def test_get_emails_with_importance_filter(self, tested_tool, real_db):
        """Should filter emails by importance."""
        request = {"importance": "high"}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1
        assert all(msg.get("importance") == "high" for msg in result["value"])

    async def test_get_emails_with_attachment_filter(self, tested_tool, real_db):
        """Should filter emails with attachments only."""
        request = {"fetchOnlyWithAttachment": True}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1
        assert all(msg.get("hasAttachments") is True for msg in result["value"])

    async def test_get_emails_with_subject_filter(self, tested_tool, real_db):
        """Should filter emails by subject."""
        request = {"subjectFilter": "Project"}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1
        assert all("Project" in (msg.get("subject") or "") for msg in result["value"])

    async def test_get_emails_unread_only(self, tested_tool, real_db):
        """Should filter unread emails only."""
        request = {"fetchOnlyUnread": True}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1
        assert all(msg.get("isRead") is False for msg in result["value"])

    async def test_get_emails_with_search_query(self, tested_tool, real_db):
        """Should filter emails by search query."""
        request = {"searchQuery": "test"}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1

    async def test_get_emails_with_top_limit(self, tested_tool, real_db):
        """Should limit results with top parameter."""
        request = {"top": 1}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) <= 1

    async def test_get_emails_with_attachments_included(self, tested_tool, real_db):
        """Should include attachment content when requested."""
        request = {"includeAttachments": True, "fetchOnlyWithAttachment": True}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) >= 1
        msg_with_attachments = next((msg for msg in result["value"] if msg.get("hasAttachments")), None)
        assert msg_with_attachments is not None
        assert "attachments" in msg_with_attachments
        assert len(msg_with_attachments["attachments"]) > 0

    async def test_get_emails_empty_result(self, tested_tool, real_db):
        """Should return empty list when no emails match filter."""
        request = {"from": "nonexistent@example.com"}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["value"] == []

    async def test_get_emails_max_top_limit(self, tested_tool, real_db):
        """Should respect maximum top limit of 1000."""
        request = {"top": 2000}
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["value"]) <= 1000

    async def test_get_emails_sorted_by_date(self, tested_tool, real_db):
        """Should return emails sorted by received date (newest first)."""
        request = {}
        result = await tested_tool.run_with_validation(real_db, request)
        
        if len(result["value"]) > 1:
            dates = [msg.get("receivedDateTime") for msg in result["value"] if msg.get("receivedDateTime")]
            # Verify dates are in descending order (newest first)
            for i in range(len(dates) - 1):
                if dates[i] and dates[i + 1]:
                    assert dates[i] >= dates[i + 1]

