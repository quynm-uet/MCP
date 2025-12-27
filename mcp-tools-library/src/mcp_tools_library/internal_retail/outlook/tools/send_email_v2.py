from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage, GraphClientReceiveFileAttachment, ImportanceEnum, SensitivityEnum
import uuid


class SendEmailV2Request(BaseModel):
    """Request model for send_email_v2 tool."""
    to: str = Field(..., description="Comma-separated list of recipient email addresses.", examples=["recipient@example.com"])
    subject: str = Field(..., description="Subject of the email.", examples=["Welcome to our newsletter"])
    body: str = Field(..., description="HTML content of the email body.", examples=["<h1>Hello and welcome!</h1>"])
    from_address: Optional[str] = Field(None, alias="From", description="Email address to send mail from (requires 'Send as' or 'Send on behalf of' permission).", examples=["me@example.com"])
    cc: Optional[str] = Field(None, alias="Cc", description="Comma-separated list of CC addresses.", examples=["copyto@example.com"])
    bcc: Optional[str] = Field(None, alias="Bcc", description="Comma-separated list of BCC addresses.", examples=["hiddencopy@example.com"])
    name: Optional[str] = Field(None, alias="Name", description="Attachment name.", examples=["attachment.pdf"])
    content_bytes: Optional[str] = Field(None, alias="ContentBytes", description="Attachment content, base64-encoded. User should encode this parameter to base64.", examples=["YXR0YWNobWVudCBkYXRh"])
    sensitivity: Optional[SensitivityEnum] = Field(None, alias="Sensitivity", description="Sensitivity of the email.", examples=["Confidential"])
    reply_to: Optional[str] = Field(None, alias="ReplyTo", description="Reply-to address.", examples=["support@example.com"])
    importance: Optional[ImportanceEnum] = Field(None, alias="Importance", description="Importance of the email.", examples=["Normal"])

    class Config:
        populate_by_name = True


class SendEmailV2Response(BaseModel):
    """Response model for send_email_v2 tool."""
    pass


class SendEmailV2Tool(Tool):
    """Send a new email message."""

    @property
    def name(self) -> str:
        return "send_email_v2"

    @property
    def description(self) -> str:
        return (
            "Sends an email message to one or more recipients, with options for specifying subject, HTML body, "
            "CC, BCC, reply-to addresses, importance, and attachments. This is the standard operation for "
            "dispatching emails directly. Attachments are base64-encoded. Does not return a message ID."
        )

    @property
    def request_model(self):
        return SendEmailV2Request

    @property
    def output_model(self):
        return SendEmailV2Response

    async def run(self, db: InMemoryDatabase, request: SendEmailV2Request) -> SendEmailV2Response:
        """Send an email message."""
        # Generate message ID
        message_id = f"AAMkAGI2{str(uuid.uuid4()).replace('-', '')[:32]}"
        internet_message_id = f"<CA+{str(uuid.uuid4()).replace('-', '')[:8]}@example.com>"
        conversation_id = f"AAQkAGI2{str(uuid.uuid4()).replace('-', '')[:32]}"
        
        # Use importance directly (Pydantic validates it)
        importance = request.importance
        
        # Create attachments if provided
        attachments = []
        has_attachments = False
        if request.name and request.content_bytes is not None:
            attachment = GraphClientReceiveFileAttachment(
                id=f"att{len(attachments) + 1}",
                name=request.name,
                content_bytes=request.content_bytes,
                content_type="application/octet-stream",
                size=len(request.content_bytes) if request.content_bytes else 0,
                is_inline=False,
                last_modified_date_time=datetime.now(),
            )
            attachments.append(attachment)
            has_attachments = True
        
        # Create message
        message = GraphClientReceiveMessage(
            id=message_id,
            from_address=request.from_address or "sender@example.com",
            to_recipients=request.to,
            cc_recipients=request.cc,
            bcc_recipients=request.bcc,
            reply_to=request.reply_to,
            subject=request.subject,
            body=request.body,
            importance=importance,
            body_preview=request.body[:100] if request.body else None,
            has_attachments=has_attachments,
            internet_message_id=internet_message_id,
            conversation_id=conversation_id,
            received_date_time=datetime.now(),
            is_read=False,
            attachments=attachments if attachments else None,
            is_html=True,
            sensitivity_label_info=None,
            folder_path="Sent Items",
            mailbox_address=None,
        )
        
        db.create(message)
        return SendEmailV2Response()

