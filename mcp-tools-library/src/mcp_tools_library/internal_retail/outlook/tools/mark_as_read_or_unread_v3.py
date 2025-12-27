from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


class MarkAsReadOrUnreadV3Request(BaseModel):
    """Request model for mark_as_read_or_unread_v3 tool."""
    message_id: str = Field(..., alias="messageId", description="ID of the email to mark.", examples=["AAMkAGI2..."])
    mailbox_address: Optional[str] = Field(None, alias="mailboxAddress", description="Address of the shared mailbox to update mail.", examples=["sharedmailbox@example.com"])
    is_read: bool = Field(..., alias="isRead", description="Set to true to mark as read, false for unread.", examples=[True])

    class Config:
        populate_by_name = True


class MarkAsReadOrUnreadV3Response(BaseModel):
    """Response model for mark_as_read_or_unread_v3 tool."""
    pass


class MarkAsReadOrUnreadV3Tool(Tool):
    """Mark an email as read or unread."""

    @property
    def name(self) -> str:
        return "mark_as_read_or_unread_v3"

    @property
    def description(self) -> str:
        return (
            "Updates the read/unread status of a specified email. Helps users organize their inboxes and automate "
            "processing by flagging messages that require action or review. Supports operation on shared mailboxes."
        )

    @property
    def request_model(self):
        return MarkAsReadOrUnreadV3Request

    @property
    def output_model(self):
        return MarkAsReadOrUnreadV3Response

    async def run(self, db: InMemoryDatabase, request: MarkAsReadOrUnreadV3Request) -> MarkAsReadOrUnreadV3Response:
        """Mark an email as read or unread."""
        messages = db.get_all(GraphClientReceiveMessage)
        
        # Find the message
        message = None
        for msg in messages:
            if msg.id == request.message_id:
                if request.mailbox_address and msg.mailbox_address != request.mailbox_address:
                    continue
                message = msg
                break
        
        if not message:
            raise Tool.ExecutionError(f"Email with messageId '{request.message_id}' not found")
        
        # Update read status
        message.is_read = request.is_read
        db.update(message)
        
        return MarkAsReadOrUnreadV3Response()


