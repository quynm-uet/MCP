import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.send_email_v2 import SendEmailV2Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


@pytest.fixture
def tested_tool():
    return SendEmailV2Tool()


@pytest.mark.anyio
class TestSendEmailV2Tool:

    async def test_send_email_success(self, tested_tool, real_db):
        """Should successfully send an email."""
        initial_count = len(real_db.get_all(GraphClientReceiveMessage))
        
        request = {
            "to": "recipient@example.com",
            "subject": "Test Subject",
            "body": "<p>Test body</p>",
            "importance": "normal",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        # Verify email was created in Sent Items
        messages = real_db.get_all(GraphClientReceiveMessage)
        assert len(messages) == initial_count + 1
        
        sent_message = next((m for m in messages if m.folder_path == "Sent Items"), None)
        assert sent_message is not None
        assert sent_message.subject == "Test Subject"
        assert sent_message.to_recipients == "recipient@example.com"

    async def test_send_email_with_attachment(self, tested_tool, real_db):
        """Should send an email with attachment."""
        request = {
            "to": "recipient@example.com",
            "subject": "Email with Attachment",
            "body": "<p>See attached file.</p>",
            "Name": "document.pdf",
            "ContentBytes": "VGhpcyBpcyBhIGRvY3VtZW50Lg==",
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        messages = real_db.get_all(GraphClientReceiveMessage)
        sent_message = next((m for m in messages if m.folder_path == "Sent Items"), None)
        assert sent_message is not None
        assert sent_message.has_attachments is True
        assert sent_message.attachments is not None
        assert len(sent_message.attachments) == 1
        assert sent_message.attachments[0].name == "document.pdf"

