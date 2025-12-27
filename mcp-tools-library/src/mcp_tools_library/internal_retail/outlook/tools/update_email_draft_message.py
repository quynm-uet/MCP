from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import (
    GraphClientReceiveMessage,
    GraphClientReceiveFileAttachment,
    ImportanceEnum,
    SensitivityEnum,
)


class UpdateEmailDraftMessageRequest(BaseModel):
    """Request model for update_email_draft_message tool."""
    to: str = Field(..., alias="To", description="Comma-separated list of recipient email addresses.", examples=["recipient@example.com"])
    subject: str = Field(..., alias="Subject", description="Subject of the email.", examples=["Quarterly Results"])
    body: str = Field(..., alias="Body", description="HTML content of the email body.", examples=["<p>See attached quarterly results.</p>"])
    from_address: Optional[str] = Field(None, alias="From", description="Email address to send mail from (requires necessary permissions).", examples=["me@example.com"])
    cc: Optional[str] = Field(None, alias="Cc", description="Comma-separated list of CC recipient email addresses.", examples=["cc@example.com"])
    bcc: Optional[str] = Field(None, alias="Bcc", description="Comma-separated list of BCC recipient email addresses.", examples=["bcc@example.com"])
    name: Optional[str] = Field(None, alias="Name", description="Attachment filename.", examples=["quarterly.pdf"])
    content_bytes: Optional[str] = Field(None, alias="ContentBytes", description="Attachment content, base64-encoded. User should encode this parameter to base64.", examples=["UERGIGF0dGFjaGVk"])
    sensitivity: Optional[SensitivityEnum] = Field(None, alias="Sensitivity", description="Sensitivity of the email.", examples=["Personal"])
    reply_to: Optional[str] = Field(None, alias="ReplyTo", description="Reply-to email addresses.", examples=["replyto@example.com"])
    importance: Optional[ImportanceEnum] = Field(None, alias="Importance", description="Importance of the email.", examples=["High"])
    message_id: str = Field(..., alias="messageId", description="Unique identifier of the draft message to update.", examples=["AAMkAGI2..."])

    class Config:
        populate_by_name = True


class UpdateEmailDraftMessageResponse(BaseModel):
    """Response model for update_email_draft_message tool."""
    internet_message_id: Optional[str] = Field(None, alias="InternetMessageId", description="The RFC2822 Internet message ID.")
    body_preview: Optional[str] = Field(None, alias="BodyPreview", description="Preview of the message body.")
    id: Optional[str] = Field(None, alias="Id", description="Unique identifier of the draft message.")
    conversation_id: Optional[str] = Field(None, alias="ConversationId", description="ID of the conversation the email belongs to.")
    has_attachments: Optional[bool] = Field(None, alias="HasAttachments", description="Indicates whether the message has attachments.")
    is_read: Optional[bool] = Field(None, alias="IsRead", description="Indicates whether the message has been read.")
    created_date_time: Optional[str] = Field(None, alias="CreatedDateTime", description="Draft creation timestamp.")
    received_date_time: Optional[str] = Field(None, alias="ReceivedDateTime", description="Timestamp when the message was received, if applicable.")
    last_modified_date_time: Optional[str] = Field(None, alias="LastModifiedDateTime", description="When the draft was last modified.")
    attachments: Optional[list] = Field(None, alias="Attachments", description="List of attachments.")
    to_recipients: Optional[list] = Field(None, alias="ToRecipients", description="List of To recipients.")
    cc_recipients: Optional[list] = Field(None, alias="CcRecipients", description="List of CC recipients.")
    bcc_recipients: Optional[list] = Field(None, alias="BccRecipients", description="List of BCC recipients.")
    reply_to: Optional[list] = Field(None, alias="ReplyTo", description="Addresses to use for replying.")
    subject: Optional[str] = Field(None, alias="Subject", description="Email subject.")
    body: Optional[dict] = Field(None, alias="Body", description="Message body.")
    from_address: Optional[dict] = Field(None, alias="From", description="Sender's email information.")
    importance: Optional[ImportanceEnum] = Field(None, alias="Importance", description="Message importance.")

    class Config:
        populate_by_name = True


class UpdateEmailDraftMessageTool(Tool):
    """Update an existing email draft message."""

    @property
    def name(self) -> str:
        return "update_email_draft_message"

    @property
    def description(self) -> str:
        return (
            "Updates the details of an existing email draft message, including recipients, subject, body, and attachments. "
            "Allows users to modify drafts as needed before sending them. Attachment content must be base64-encoded. "
            "This function ensures the draft reflects the most current edits before final dispatch."
        )

    @property
    def request_model(self):
        return UpdateEmailDraftMessageRequest

    @property
    def output_model(self):
        return UpdateEmailDraftMessageResponse

    async def run(self, db: InMemoryDatabase, request: UpdateEmailDraftMessageRequest) -> UpdateEmailDraftMessageResponse:
        """Update an existing draft email message."""
        messages = db.get_all(GraphClientReceiveMessage)
        
        # Find the draft
        draft = None
        for msg in messages:
            if msg.id == request.message_id and msg.folder_path == "Drafts":
                draft = msg
                break
        
        if not draft:
            raise Tool.ExecutionError(f"Draft with messageId '{request.message_id}' not found")
        
        # Update fields
        now = datetime.now()
        draft.subject = request.subject
        draft.body = request.body
        draft.to_recipients = request.to
        draft.cc_recipients = request.cc
        draft.bcc_recipients = request.bcc
        draft.reply_to = request.reply_to
        draft.body_preview = request.body[:100] if request.body else None
        # Note: GraphClientReceiveMessage doesn't have last_modified_date_time field
        # Using received_date_time to track when draft was last modified
        draft.received_date_time = now
        
        if request.from_address:
            draft.from_address = request.from_address
        
        if request.importance is not None:
            draft.importance = request.importance
        
        # Update attachments if provided
        if request.name and request.content_bytes:
            attachment = GraphClientReceiveFileAttachment(
                id=f"att{len(draft.attachments or []) + 1}",
                name=request.name,
                content_bytes=request.content_bytes,
                content_type="application/octet-stream",
                size=len(request.content_bytes) if request.content_bytes else 0,
                is_inline=False,
                last_modified_date_time=now,
            )
            if draft.attachments:
                draft.attachments.append(attachment)
            else:
                draft.attachments = [attachment]
            draft.has_attachments = True
        
        db.update(draft)
        
        # Format response
        to_recipients_list = [
            {"EmailAddress": {"Address": email.strip()}}
            for email in (draft.to_recipients or "").split(",") if email.strip()
        ]
        cc_recipients_list = [
            {"EmailAddress": {"Address": email.strip()}}
            for email in (draft.cc_recipients or "").split(",") if draft.cc_recipients and email.strip()
        ]
        bcc_recipients_list = [
            {"EmailAddress": {"Address": email.strip()}}
            for email in (draft.bcc_recipients or "").split(",") if draft.bcc_recipients and email.strip()
        ]
        reply_to_list = [
            {"EmailAddress": {"Address": email.strip()}}
            for email in (draft.reply_to or "").split(",") if draft.reply_to and email.strip()
        ]
        
        attachments_list = []
        if draft.attachments:
            attachments_list = [
                {
                    "Name": att.name,
                    "ContentBytes": att.content_bytes,
                }
                for att in draft.attachments
            ]
        
        return UpdateEmailDraftMessageResponse(
            internet_message_id=draft.internet_message_id,
            body_preview=draft.body_preview,
            id=draft.id,
            conversation_id=draft.conversation_id,
            has_attachments=draft.has_attachments,
            is_read=draft.is_read,
            created_date_time=draft.received_date_time.isoformat() if draft.received_date_time else None,
            received_date_time=draft.received_date_time.isoformat() if draft.received_date_time else None,
            last_modified_date_time=now.isoformat(),
            attachments=attachments_list,
            to_recipients=to_recipients_list,
            cc_recipients=cc_recipients_list,
            bcc_recipients=bcc_recipients_list,
            reply_to=reply_to_list,
            subject=draft.subject,
            body={"Content": draft.body, "ContentType": "HTML"},
            from_address={"EmailAddress": {"Address": draft.from_address}} if draft.from_address else None,
            importance=draft.importance,
        )

