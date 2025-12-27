import pytest
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.tools.get_email_v2 import GetEmailV2Tool


@pytest.fixture
def tested_tool():
    return GetEmailV2Tool()


@pytest.mark.anyio
class TestGetEmailV2Tool:

    async def test_get_email_by_id(self, tested_tool, real_db):
        """Should retrieve an email by its ID."""
        request = {
            "messageId": "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB",
            "includeAttachments": False,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result["id"] == request["messageId"]
        assert result["subject"] == "Test Email"
        assert result.get("from") == "sender@example.com" or result.get("from_address") == "sender@example.com"
        assert result.get("toRecipients") == "recipient@example.com" or result.get("to_recipients") == "recipient@example.com"
        assert result.get("isRead") is False or result.get("is_read") is False

    async def test_get_email_with_attachments(self, tested_tool, real_db):
        """Should retrieve an email with attachments when requested."""
        request = {
            "messageId": "AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAC",
            "includeAttachments": True,
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert result.get("hasAttachments") is True or result.get("has_attachments") is True
        assert result.get("attachments") is not None
        assert len(result.get("attachments", [])) == 1
        assert result.get("attachments", [])[0].get("name") == "report.pdf"

    async def test_email_not_found_raises(self, tested_tool, real_db):
        """Should raise an error if email does not exist."""
        request = {"messageId": "NONEXISTENT"}
        with pytest.raises(Tool.ExecutionError, match="not found"):
            await tested_tool.run_with_validation(real_db, request)

