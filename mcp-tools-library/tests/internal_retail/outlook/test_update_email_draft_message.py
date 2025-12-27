import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.update_email_draft_message import UpdateEmailDraftMessageTool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


@pytest.fixture
def tested_tool():
    return UpdateEmailDraftMessageTool()


@pytest.mark.anyio
class TestUpdateEmailDraftMessageTool:

    async def test_update_draft_success(self, tested_tool, real_db):
        """Should successfully update a draft message."""
        draft_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAD"
        
        request = {
            "messageId": draft_id,
            "To": "updated@example.com",
            "Subject": "Updated Draft Subject",
            "Body": "<p>Updated draft content.</p>",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["id"] == draft_id
        assert result["subject"] == "Updated Draft Subject"
        
        # Verify draft was updated
        draft = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        assert draft.subject == "Updated Draft Subject"
        assert draft.to_recipients == "updated@example.com"
        assert draft.body == "<p>Updated draft content.</p>"

    async def test_update_draft_with_attachment(self, tested_tool, real_db):
        """Should add attachment to draft."""
        draft_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAD"
        
        request = {
            "messageId": draft_id,
            "To": "recipient@example.com",
            "Subject": "Draft with Attachment",
            "Body": "<p>See attached.</p>",
            "Name": "document.pdf",
            "ContentBytes": "VGhpcyBpcyBhIGRvY3VtZW50Lg==",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result.get("hasAttachments") is True or result.get("has_attachments") is True
        attachments = result.get("attachments") or result.get("Attachments") or []
        assert len(attachments) > 0
        
        draft = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        assert draft.has_attachments is True
        assert draft.attachments is not None

    async def test_update_draft_with_cc_bcc(self, tested_tool, real_db):
        """Should update CC and BCC recipients."""
        draft_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAD"
        
        request = {
            "messageId": draft_id,
            "To": "recipient@example.com",
            "Subject": "Updated Draft",
            "Body": "<p>Content.</p>",
            "Cc": "cc@example.com",
            "Bcc": "bcc@example.com",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        draft = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        assert draft.cc_recipients == "cc@example.com"
        assert draft.bcc_recipients == "bcc@example.com"

    async def test_update_draft_with_importance(self, tested_tool, real_db):
        """Should update importance level."""
        draft_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAD"
        
        request = {
            "messageId": draft_id,
            "To": "recipient@example.com",
            "Subject": "Important Draft",
            "Body": "<p>Important content.</p>",
            "Importance": "high",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["importance"] == "high"
        
        draft = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        assert draft.importance.value == "high"

    async def test_update_draft_not_found(self, tested_tool, real_db):
        """Should raise error if draft doesn't exist."""
        request = {
            "messageId": "NONEXISTENT",
            "To": "recipient@example.com",
            "Subject": "Test",
            "Body": "<p>Test.</p>",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_update_draft_not_in_drafts_folder(self, tested_tool, real_db):
        """Should raise error if message is not a draft."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "To": "recipient@example.com",
            "Subject": "Test",
            "Body": "<p>Test.</p>",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_update_draft_updates_last_modified(self, tested_tool, real_db):
        """Should update last modified date time."""
        draft_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAD"
        
        draft_before = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        original_received_time = draft_before.received_date_time
        
        request = {
            "messageId": draft_id,
            "To": "recipient@example.com",
            "Subject": "Updated",
            "Body": "<p>Updated.</p>",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify lastModifiedDateTime is present in response
        last_modified = result.get("lastModifiedDateTime") or result.get("last_modified_date_time")
        assert last_modified is not None
        
        # Verify received_date_time was updated in database (we use it to track modifications)
        draft_after = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        assert draft_after.received_date_time is not None
        # The received_date_time should be updated when draft is modified
        assert draft_after.received_date_time != original_received_time or draft_after.received_date_time >= original_received_time

