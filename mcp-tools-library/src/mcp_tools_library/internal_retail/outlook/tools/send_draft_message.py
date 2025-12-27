from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage


class SendDraftMessageRequest(BaseModel):
    """Request model for send_draft_message tool."""
    message_id: str = Field(..., alias="messageId", description="Unique identifier of the draft message to send.", examples=["AAMkAGI2..."])

    class Config:
        populate_by_name = True


class SendDraftMessageResponse(BaseModel):
    """Response model for send_draft_message tool."""
    pass


class SendDraftMessageTool(Tool):
    """Send a previously drafted email message."""

    @property
    def name(self) -> str:
        return "send_draft_message"

    @property
    def description(self) -> str:
        return (
            "Sends a message that was previously created and saved as a draft. The message will be dispatched to its "
            "specified recipients and moved out of the draft state. This function is used when a user has finished "
            "composing or editing a draft and is ready to send it."
        )

    @property
    def request_model(self):
        return SendDraftMessageRequest

    @property
    def output_model(self):
        return SendDraftMessageResponse

    async def run(self, db: InMemoryDatabase, request: SendDraftMessageRequest) -> SendDraftMessageResponse:
        """Send a draft message."""
        messages = db.get_all(GraphClientReceiveMessage)
        
        # Find the draft
        draft = None
        for msg in messages:
            if msg.id == request.message_id and msg.folder_path == "Drafts":
                draft = msg
                break
        
        if not draft:
            raise Tool.ExecutionError(f"Draft with messageId '{request.message_id}' not found")
        
        # Move draft to Sent Items
        draft.folder_path = "Sent Items"
        db.update(draft)
        
        return SendDraftMessageResponse()


