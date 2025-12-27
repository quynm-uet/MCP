import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.draft_email_message import DraftEmailMessageTool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


@pytest.fixture
def tested_tool():
    return DraftEmailMessageTool()


@pytest.mark.anyio
class TestDraftEmailMessageTool:

    async def test_create_draft_success(self, tested_tool, real_db):
        """Should successfully create a draft email."""
        initial_count = len(real_db.get_all(GraphClientReceiveMessage))
        
        request = {
            "To": "recipient@example.com",
            "Subject": "New Draft",
            "Body": "<p>This is a draft message.</p>",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["id"] is not None
        assert result["subject"] == "New Draft"
        assert result.get("toRecipients") is not None or result.get("to_recipients") is not None
        
        # Verify draft was created
        messages = real_db.get_all(GraphClientReceiveMessage)
        assert len(messages) == initial_count + 1
        
        draft = next((m for m in messages if m.id == result["id"]), None)
        assert draft is not None
        assert draft.folder_path == "Drafts"
        assert draft.subject == "New Draft"

    async def test_create_draft_with_attachment(self, tested_tool, real_db):
        """Should create draft with attachment."""
        request = {
            "To": "recipient@example.com",
            "Subject": "Draft with Attachment",
            "Body": "<p>See attached file.</p>",
            "Name": "document.pdf",
            "ContentBytes": "VGhpcyBpcyBhIGRvY3VtZW50Lg==",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result.get("hasAttachments") is True or result.get("has_attachments") is True
        assert result.get("attachments") is not None
        attachments = result.get("attachments") or result.get("Attachments") or []
        assert len(attachments) == 1
        assert attachments[0].get("Name") == "document.pdf" or attachments[0].get("name") == "document.pdf"

    async def test_create_draft_with_cc_bcc(self, tested_tool, real_db):
        """Should create draft with CC and BCC recipients."""
        request = {
            "To": "recipient@example.com",
            "Subject": "Draft with CC/BCC",
            "Body": "<p>Test message.</p>",
            "Cc": "cc@example.com",
            "Bcc": "bcc@example.com",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        cc_recipients = result.get("ccRecipients") or result.get("cc_recipients") or []
        bcc_recipients = result.get("bccRecipients") or result.get("bcc_recipients") or []
        assert len(cc_recipients) == 1
        assert len(bcc_recipients) == 1

    async def test_create_draft_with_importance(self, tested_tool, real_db):
        """Should create draft with importance level."""
        request = {
            "To": "recipient@example.com",
            "Subject": "Important Draft",
            "Body": "<p>Important message.</p>",
            "Importance": "high",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result.get("importance") == "high" or result.get("Importance") == "high"

    async def test_update_existing_draft(self, tested_tool, real_db):
        """Should update an existing draft."""
        draft_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAD"
        
        request = {
            "To": "updated@example.com",
            "Subject": "Updated Draft",
            "Body": "<p>Updated content.</p>",
            "messageId": draft_id,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["id"] == draft_id
        assert result["subject"] == "Updated Draft"
        
        # Verify draft was updated
        draft = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        assert draft.subject == "Updated Draft"
        assert draft.to_recipients == "updated@example.com"

    async def test_update_draft_not_found(self, tested_tool, real_db):
        """Should raise error if draft to update doesn't exist."""
        request = {
            "To": "recipient@example.com",
            "Subject": "Test",
            "Body": "<p>Test.</p>",
            "messageId": "NONEXISTENT",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_create_draft_with_reply_to(self, tested_tool, real_db):
        """Should create draft with reply-to address."""
        request = {
            "To": "recipient@example.com",
            "Subject": "Draft with Reply-To",
            "Body": "<p>Test.</p>",
            "ReplyTo": "replyto@example.com",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        reply_to = result.get("replyTo") or result.get("reply_to") or []
        assert reply_to is not None
        assert len(reply_to) == 1

