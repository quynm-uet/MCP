import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.delete_email_v2 import DeleteEmailV2Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


@pytest.fixture
def tested_tool():
    return DeleteEmailV2Tool()


@pytest.mark.anyio
class TestDeleteEmailV2Tool:

    async def test_delete_email_success(self, tested_tool, real_db):
        """Should successfully delete an email."""
        initial_count = len(real_db.get_all(GraphClientReceiveMessage))
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {"messageId": message_id}
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify email was deleted
        messages = real_db.get_all(GraphClientReceiveMessage)
        assert len(messages) == initial_count - 1
        
        # Verify the specific email is gone
        deleted_message = next((m for m in messages if m.id == message_id), None)
        assert deleted_message is None

    async def test_delete_email_not_found(self, tested_tool, real_db):
        """Should raise an error if email does not exist."""
        request = {"messageId": "NONEXISTENT"}
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_delete_email_with_mailbox_address(self, tested_tool, real_db):
        """Should delete email from specified mailbox."""
        initial_count = len(real_db.get_all(GraphClientReceiveMessage))
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "mailboxAddress": None,  # No mailbox filter
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify email was deleted
        messages = real_db.get_all(GraphClientReceiveMessage)
        assert len(messages) == initial_count - 1

    async def test_delete_email_wrong_mailbox(self, tested_tool, real_db):
        """Should not delete email if mailbox address doesn't match."""
        initial_count = len(real_db.get_all(GraphClientReceiveMessage))
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        request = {
            "messageId": message_id,
            "mailboxAddress": "wrong@example.com",
        }
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)
        
        # Verify email was not deleted
        messages = real_db.get_all(GraphClientReceiveMessage)
        assert len(messages) == initial_count


