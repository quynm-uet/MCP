import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.reply_to_email_v3 import ReplyToEmailV3Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


@pytest.fixture
def tested_tool():
    return ReplyToEmailV3Tool()


@pytest.mark.anyio
class TestReplyToEmailV3Tool:

    async def test_reply_to_sender(self, tested_tool, real_db):
        """Should reply to the sender only."""
        initial_count = len(real_db.get_all(GraphClientReceiveMessage))
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "Body": "<p>Thank you for your message.</p>",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify reply was created
        messages = real_db.get_all(GraphClientReceiveMessage)
        assert len(messages) == initial_count + 1
        
        reply = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Re:")), None)
        assert reply is not None
        assert reply.to_recipients == "sender@example.com"
        assert "Re:" in reply.subject

    async def test_reply_all(self, tested_tool, real_db):
        """Should reply to all recipients when ReplyAll is true."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAC"
        
        request = {
            "messageId": message_id,
            "ReplyAll": True,
            "Body": "<p>Reply to all.</p>",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        messages = real_db.get_all(GraphClientReceiveMessage)
        reply = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Re:")), None)
        assert reply is not None
        # Should include original sender and recipients
        assert "manager@example.com" in reply.to_recipients or "team@example.com" in reply.to_recipients

    async def test_reply_with_custom_subject(self, tested_tool, real_db):
        """Should use custom subject if provided."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "Subject": "Custom Reply Subject",
            "Body": "<p>Reply content.</p>",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        messages = real_db.get_all(GraphClientReceiveMessage)
        reply = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Re:")), None)
        assert reply is not None
        assert "Custom Reply Subject" in reply.subject

    async def test_reply_with_attachment(self, tested_tool, real_db):
        """Should include attachment in reply."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "Body": "<p>See attached.</p>",
            "Name": "reply_attachment.pdf",
            "ContentBytes": "c2FtcGxlIGNvbnRlbnQ=",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        messages = real_db.get_all(GraphClientReceiveMessage)
        reply = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Re:")), None)
        assert reply is not None
        assert reply.has_attachments is True
        assert reply.attachments is not None
        assert len(reply.attachments) == 1

    async def test_reply_with_importance(self, tested_tool, real_db):
        """Should set importance level for reply."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "Body": "<p>High priority reply.</p>",
            "Importance": "high",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        messages = real_db.get_all(GraphClientReceiveMessage)
        reply = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Re:")), None)
        assert reply is not None
        assert reply.importance.value == "high"

    async def test_reply_not_found(self, tested_tool, real_db):
        """Should raise error if email to reply to doesn't exist."""
        request = {
            "messageId": "NONEXISTENT",
            "Body": "<p>Reply.</p>",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_reply_includes_original_message(self, tested_tool, real_db):
        """Should include original message in reply body."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        original = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        
        request = {
            "messageId": message_id,
            "Body": "<p>My reply.</p>",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        messages = real_db.get_all(GraphClientReceiveMessage)
        reply = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Re:")), None)
        assert reply is not None
        assert "Original Message" in reply.body or original.subject in reply.body

