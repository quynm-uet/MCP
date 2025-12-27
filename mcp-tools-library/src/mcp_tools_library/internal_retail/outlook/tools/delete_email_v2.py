from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


class DeleteEmailV2Request(BaseModel):
    """Request model for delete_email_v2 tool."""
    message_id: str = Field(..., alias="messageId", description="Unique identifier of the email to delete.", examples=["AAMkAGI2..."])
    mailbox_address: Optional[str] = Field(None, alias="mailboxAddress", description="Address of the shared mailbox to delete mail from.", examples=["sharedmailbox@example.com"])

    class Config:
        populate_by_name = True


class DeleteEmailV2Response(BaseModel):
    """Response model for delete_email_v2 tool."""
    pass


class DeleteEmailV2Tool(Tool):
    """Delete an email message by ID."""

    @property
    def name(self) -> str:
        return "delete_email_v2"

    @property
    def description(self) -> str:
        return (
            "Deletes a specified email message using its unique ID from the mailbox or a specified shared mailbox. "
            "This operation is irreversible and is used to remove unwanted or processed messages, maintaining mailbox "
            "organization and compliance."
        )

    @property
    def request_model(self):
        return DeleteEmailV2Request

    @property
    def output_model(self):
        return DeleteEmailV2Response

    async def run(self, db: InMemoryDatabase, request: DeleteEmailV2Request) -> DeleteEmailV2Response:
        """Delete an email message."""
        messages = db.get_all(GraphClientReceiveMessage)
        
        # Find the message
        message = None
        for msg in messages:
            if msg.id == request.message_id:
                # Check mailbox if specified
                if request.mailbox_address and msg.mailbox_address != request.mailbox_address:
                    continue
                message = msg
                break
        
        if not message:
            raise Tool.ExecutionError(f"Email with messageId '{request.message_id}' not found")
        
        db.delete(message)
        return DeleteEmailV2Response()

