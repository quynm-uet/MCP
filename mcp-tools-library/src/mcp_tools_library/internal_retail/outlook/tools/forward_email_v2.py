from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage
import uuid


class ForwardEmailV2Request(BaseModel):
    """Request model for forward_email_v2 tool."""
    message_id: str = Field(..., alias="message_id", description="ID of the message to forward.", examples=["AAMkAGI2..."])
    mailbox_address: Optional[str] = Field(None, alias="mailboxAddress", description="Address of the shared mailbox to forward mail from.", examples=["sharedmailbox@example.com"])
    comment: Optional[str] = Field(None, alias="Comment", description="Comment or note to include in the forwarded message.", examples=["See below for your reference."])
    to_recipients: str = Field(..., alias="ToRecipients", description="Semicolon-separated list of recipients to forward the message to.", examples=["otheruser@example.com;another@example.com"])

    class Config:
        populate_by_name = True


class ForwardEmailV2Response(BaseModel):
    """Response model for forward_email_v2 tool."""
    pass


class ForwardEmailV2Tool(Tool):
    """Forward an email to one or more recipients."""

    @property
    def name(self) -> str:
        return "forward_email_v2"

    @property
    def description(self) -> str:
        return (
            "Forwards an existing email message to specified recipients. Optionally includes a comment or message in the forward "
            "and supports forwarding from shared mailboxes. The message to forward is identified by its unique ID, and the new "
            "recipients are provided as a semicolon-separated list."
        )

    @property
    def request_model(self):
        return ForwardEmailV2Request

    @property
    def output_model(self):
        return ForwardEmailV2Response

    async def run(self, db: InMemoryDatabase, request: ForwardEmailV2Request) -> ForwardEmailV2Response:
        """Forward an email message."""
        messages = db.get_all(GraphClientReceiveMessage)
        
        # Find the original message
        original = None
        for msg in messages:
            if msg.id == request.message_id:
                if request.mailbox_address and msg.mailbox_address != request.mailbox_address:
                    continue
                original = msg
                break
        
        if not original:
            raise Tool.ExecutionError(f"Email with message_id '{request.message_id}' not found")
        
        # Create forwarded message
        message_id = f"AAMkAGI2{str(uuid.uuid4()).replace('-', '')[:32]}"
        internet_message_id = f"<CA+{str(uuid.uuid4()).replace('-', '')[:8]}@example.com>"
        
        # Build forwarded body
        forwarded_body = f"{request.comment or ''}\n\n--- Forwarded Message ---\n"
        forwarded_body += f"From: {original.from_address}\n"
        forwarded_body += f"To: {original.to_recipients}\n"
        forwarded_body += f"Subject: {original.subject}\n"
        forwarded_body += f"Date: {original.received_date_time.isoformat() if original.received_date_time else ''}\n\n"
        forwarded_body += original.body or ""
        
        forwarded_message = GraphClientReceiveMessage(
            id=message_id,
            from_address=original.from_address,
            to_recipients=request.to_recipients,
            cc_recipients=None,
            bcc_recipients=None,
            reply_to=None,
            subject=f"Fwd: {original.subject}",
            body=forwarded_body,
            importance=original.importance,
            body_preview=forwarded_body[:100],
            has_attachments=original.has_attachments,
            internet_message_id=internet_message_id,
            conversation_id=original.conversation_id,
            received_date_time=datetime.now(),
            is_read=False,
            attachments=original.attachments,
            is_html=original.is_html,
            sensitivity_label_info=original.sensitivity_label_info,
            folder_path="Sent Items",
            mailbox_address=request.mailbox_address,
        )
        
        db.create(forwarded_message)
        return ForwardEmailV2Response()


