from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import (
    GraphClientReceiveMessage,
    GraphClientReceiveFileAttachment,
    ImportanceEnum,
)
import uuid


class ReplyToEmailV3Request(BaseModel):
    """Request model for reply_to_email_v3 tool."""
    message_id: str = Field(..., alias="messageId", description="Unique identifier of the email to reply to.", examples=["AAMkAGI2..."])
    to: Optional[str] = Field(None, alias="To", description="Comma-separated list of email addresses for To field.", examples=["recipient@example.com"])
    cc: Optional[str] = Field(None, alias="Cc", description="Comma-separated list of email addresses for CC.", examples=["ccuser@example.com"])
    bcc: Optional[str] = Field(None, alias="Bcc", description="Comma-separated list of email addresses for BCC.", examples=["bccuser@example.com"])
    subject: Optional[str] = Field(None, alias="Subject", description="Subject of the reply email. If empty, uses the original subject.", examples=["Re: Your request"])
    body: Optional[str] = Field(None, alias="Body", description="HTML content for the reply.", examples=["<p>Thank you for your message.</p>"])
    reply_all: Optional[bool] = Field(None, alias="ReplyAll", description="True to reply to all recipients.", examples=[False])
    importance: Optional[ImportanceEnum] = Field(None, alias="Importance", description="Pick an importance (Low, Normal, High).", examples=["Normal"])
    name: Optional[str] = Field(None, alias="Name", description="Attachment name.", examples=["reply_attachment.pdf"])
    content_bytes: Optional[str] = Field(None, alias="ContentBytes", description="Attachment content, base64-encoded. User should encode this parameter to base64.", examples=["c2FtcGxlIGNvbnRlbnQ="])
    mailbox_address: Optional[str] = Field(None, alias="mailboxAddress", description="Address of the shared mailbox to reply from.", examples=["sharedmailbox@example.com"])

    class Config:
        populate_by_name = True


class ReplyToEmailV3Response(BaseModel):
    """Response model for reply_to_email_v3 tool."""
    pass


class ReplyToEmailV3Tool(Tool):
    """Reply to an email, optionally to all recipients, with custom content and attachment."""

    @property
    def name(self) -> str:
        return "reply_to_email_v3"

    @property
    def description(self) -> str:
        return (
            "Replies to a specific email, with options for specifying recipients, subject, body content (as HTML), and attachments. "
            "Supports reply-all, choosing importance, and sending from a shared mailbox. Attachments must be base64-encoded."
        )

    @property
    def request_model(self):
        return ReplyToEmailV3Request

    @property
    def output_model(self):
        return ReplyToEmailV3Response

    async def run(self, db: InMemoryDatabase, request: ReplyToEmailV3Request) -> ReplyToEmailV3Response:
        """Reply to an email message."""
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
            raise Tool.ExecutionError(f"Email with messageId '{request.message_id}' not found")
        
        # Determine recipients
        if request.reply_all:
            # Reply to all: original sender + all recipients
            to_list = []
            if original.from_address:
                to_list.append(original.from_address)
            if original.to_recipients:
                to_list.extend([email.strip() for email in original.to_recipients.split(";") if email.strip()])
            if original.cc_recipients:
                to_list.extend([email.strip() for email in original.cc_recipients.split(";") if email.strip()])
            to_recipients = ";".join(set(to_list))  # Remove duplicates
        else:
            # Reply to sender only
            to_recipients = request.to or original.from_address or ""
        
        # Build reply subject
        reply_subject = request.subject or f"Re: {original.subject or ''}"
        if not reply_subject.startswith("Re:"):
            reply_subject = f"Re: {reply_subject}"
        
        # Build reply body
        reply_body = request.body or "<p>Thank you for your message.</p>"
        reply_body += f"\n\n--- Original Message ---\n"
        reply_body += f"From: {original.from_address}\n"
        reply_body += f"Subject: {original.subject}\n"
        reply_body += f"Date: {original.received_date_time.isoformat() if original.received_date_time else ''}\n\n"
        reply_body += original.body or ""
        
        # Use importance from request or original message
        importance = request.importance if request.importance is not None else original.importance
        
        # Create attachments if provided
        attachments = []
        has_attachments = False
        if request.name and request.content_bytes:
            attachment = GraphClientReceiveFileAttachment(
                id="att1",
                name=request.name,
                content_bytes=request.content_bytes,
                content_type="application/octet-stream",
                size=len(request.content_bytes) if request.content_bytes else 0,
                is_inline=False,
                last_modified_date_time=datetime.now(),
            )
            attachments.append(attachment)
            has_attachments = True
        
        # Create reply message
        message_id = f"AAMkAGI2{str(uuid.uuid4()).replace('-', '')[:32]}"
        internet_message_id = f"<CA+{str(uuid.uuid4()).replace('-', '')[:8]}@example.com>"
        
        reply_message = GraphClientReceiveMessage(
            id=message_id,
            from_address=request.mailbox_address or original.from_address,
            to_recipients=to_recipients,
            cc_recipients=request.cc,
            bcc_recipients=request.bcc,
            reply_to=None,
            subject=reply_subject,
            body=reply_body,
            importance=importance,
            body_preview=reply_body[:100],
            has_attachments=has_attachments,
            internet_message_id=internet_message_id,
            conversation_id=original.conversation_id,
            received_date_time=datetime.now(),
            is_read=False,
            attachments=attachments if attachments else None,
            is_html=True,
            sensitivity_label_info=None,
            folder_path="Sent Items",
            mailbox_address=request.mailbox_address,
        )
        
        db.create(reply_message)
        return ReplyToEmailV3Response()

