import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.mark_as_read_or_unread_v3 import MarkAsReadOrUnreadV3Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


@pytest.fixture
def tested_tool():
    return MarkAsReadOrUnreadV3Tool()


@pytest.mark.anyio
class TestMarkAsReadOrUnreadV3Tool:

    async def test_mark_as_read(self, tested_tool, real_db):
        """Should mark an email as read."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        # Verify initial state is unread
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.is_read is False
        
        request = {
            "messageId": message_id,
            "isRead": True,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify email is now read
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.is_read is True

    async def test_mark_as_unread(self, tested_tool, real_db):
        """Should mark an email as unread."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAC"
        
        # Verify initial state is read
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.is_read is True
        
        request = {
            "messageId": message_id,
            "isRead": False,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify email is now unread
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.is_read is False

    async def test_mark_not_found(self, tested_tool, real_db):
        """Should raise error if email doesn't exist."""
        request = {
            "messageId": "NONEXISTENT",
            "isRead": True,
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_mark_with_mailbox_address(self, tested_tool, real_db):
        """Should mark email from specified mailbox."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "isRead": True,
            "mailboxAddress": None,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.is_read is True

    async def test_mark_wrong_mailbox(self, tested_tool, real_db):
        """Should not mark email if mailbox doesn't match."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        initial_read_state = real_db.get_by_id(GraphClientReceiveMessage, message_id).is_read
        
        request = {
            "messageId": message_id,
            "isRead": not initial_read_state,
            "mailboxAddress": "wrong@example.com",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)
        
        # Verify state didn't change
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.is_read == initial_read_state


