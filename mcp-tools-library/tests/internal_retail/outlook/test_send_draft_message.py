import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.send_draft_message import SendDraftMessageTool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


@pytest.fixture
def tested_tool():
    return SendDraftMessageTool()


@pytest.mark.anyio
class TestSendDraftMessageTool:

    async def test_send_draft_success(self, tested_tool, real_db):
        """Should successfully send a draft message."""
        draft_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAD"
        
        # Verify draft exists and is in Drafts folder
        draft = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        assert draft.folder_path == "Drafts"
        
        request = {"messageId": draft_id}
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify draft was moved to Sent Items
        sent_message = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        assert sent_message.folder_path == "Sent Items"
        assert sent_message.subject == "Draft Email"

    async def test_send_draft_not_found(self, tested_tool, real_db):
        """Should raise error if draft doesn't exist."""
        request = {"messageId": "NONEXISTENT"}
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_send_draft_not_in_drafts_folder(self, tested_tool, real_db):
        """Should raise error if message is not a draft."""
        message_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB"
        
        # Verify message is not in Drafts
        message = real_db.get_by_id(GraphClientReceiveMessage, message_id)
        assert message.folder_path != "Drafts"
        
        request = {"messageId": message_id}
        
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

    async def test_send_draft_preserves_content(self, tested_tool, real_db):
        """Should preserve all draft content when sending."""
        draft_id = "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAD"
        
        draft_before = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        original_subject = draft_before.subject
        original_body = draft_before.body
        original_to = draft_before.to_recipients
        
        request = {"messageId": draft_id}
        result = await tested_tool.run_with_validation(real_db, request)
        
        sent_message = real_db.get_by_id(GraphClientReceiveMessage, draft_id)
        assert sent_message.subject == original_subject
        assert sent_message.body == original_body
        assert sent_message.to_recipients == original_to


