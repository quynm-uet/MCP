import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.forward_email_v2 import ForwardEmailV2Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


@pytest.fixture
def tested_tool():
    return ForwardEmailV2Tool()


@pytest.mark.anyio
class TestForwardEmailV2Tool:

    async def test_forward_email_success(self, tested_tool, real_db):
        """Should successfully forward an email."""
        initial_count = len(real_db.get_all(GraphClientReceiveMessage))
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "message_id": message_id,
            "ToRecipients": "forwarded@example.com",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify forwarded message was created
        messages = real_db.get_all(GraphClientReceiveMessage)
        assert len(messages) == initial_count + 1
        
        forwarded = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Fwd:")), None)
        assert forwarded is not None
        assert forwarded.to_recipients == "forwarded@example.com"
        assert "Fwd:" in forwarded.subject

    async def test_forward_email_with_comment(self, tested_tool, real_db):
        """Should forward email with comment."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "message_id": message_id,
            "ToRecipients": "forwarded@example.com",
            "Comment": "Please review this email.",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify comment is in forwarded body
        messages = real_db.get_all(GraphClientReceiveMessage)
        forwarded = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Fwd:")), None)
        assert forwarded is not None
        assert "Please review this email." in forwarded.body

    async def test_forward_email_with_attachments(self, tested_tool, real_db):
        """Should forward email with attachments."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAC"
        
        request = {
            "message_id": message_id,
            "ToRecipients": "forwarded@example.com",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify attachments are preserved
        messages = real_db.get_all(GraphClientReceiveMessage)
        forwarded = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Fwd:")), None)
        assert forwarded is not None
        assert forwarded.has_attachments is True
        assert forwarded.attachments is not None

    async def test_forward_email_not_found(self, tested_tool, real_db):
        """Should raise error if email to forward doesn't exist."""
        request = {
            "message_id": "NONEXISTENT",
            "ToRecipients": "forwarded@example.com",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_forward_email_multiple_recipients(self, tested_tool, real_db):
        """Should forward to multiple recipients."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "message_id": message_id,
            "ToRecipients": "user1@example.com;user2@example.com",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        messages = real_db.get_all(GraphClientReceiveMessage)
        forwarded = next((m for m in messages if m.folder_path == "Sent Items" and m.subject.startswith("Fwd:")), None)
        assert forwarded is not None
        assert "user1@example.com" in forwarded.to_recipients
        assert "user2@example.com" in forwarded.to_recipients


