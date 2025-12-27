import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.move_email_v2 import MoveEmailV2Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


@pytest.fixture
def tested_tool():
    return MoveEmailV2Tool()


@pytest.mark.anyio
class TestMoveEmailV2Tool:

    async def test_move_email_success(self, tested_tool, real_db):
        """Should successfully move an email to a different folder."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "folderPath": "Archive/2024",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify email was moved
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.folder_path == "Archive/2024"
        
        # Verify response contains email data
        assert result["id"] == message_id
        assert result["subject"] == message.subject

    async def test_move_email_not_found(self, tested_tool, real_db):
        """Should raise error if email doesn't exist."""
        request = {
            "messageId": "NONEXISTENT",
            "folderPath": "Archive",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_move_email_with_mailbox_address(self, tested_tool, real_db):
        """Should move email from specified mailbox."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "folderPath": "Archive/2024",
            "mailboxAddress": None,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.folder_path == "Archive/2024"

    async def test_move_email_preserves_attachments(self, tested_tool, real_db):
        """Should preserve attachments when moving email."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAC"
        
        request = {
            "messageId": message_id,
            "folderPath": "Archive/2024",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.has_attachments is True
        assert result.get("hasAttachments") is True or result.get("has_attachments") is True
        assert result.get("attachments") is not None

    async def test_move_email_response_contains_all_fields(self, tested_tool, real_db):
        """Should return complete email data in response."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "folderPath": "Archive/2024",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify all expected fields are present
        assert "id" in result
        assert "subject" in result
        assert "from" in result or "from_address" in result
        assert "toRecipients" in result or "to_recipients" in result
        assert "folderPath" not in result  # Folder path is not in response model

