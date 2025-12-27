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
import uuid


class DraftEmailMessageRequest(BaseModel):
    """Request model for draft_email_message tool."""
    to: str = Field(..., alias="To", description="Comma-separated list of recipient email addresses.", examples=["user@example.com"])
    subject: str = Field(..., alias="Subject", description="Subject of the email.", examples=["Monthly Report"])
    body: str = Field(..., alias="Body", description="HTML content of the email body.", examples=["<p>Here is the monthly report attached.</p>"])
    from_address: Optional[str] = Field(None, alias="From", description="Email address to send mail from (requires 'Send as' or 'Send on behalf of' permission).", examples=["me@example.com"])
    cc: Optional[str] = Field(None, alias="Cc", description="Comma-separated list of CC recipient email addresses.", examples=["ccuser@example.com"])
    bcc: Optional[str] = Field(None, alias="Bcc", description="Comma-separated list of BCC recipient email addresses.", examples=["bccuser@example.com"])
    name: Optional[str] = Field(None, alias="Name", description="Attachment filename.", examples=["report.pdf"])
    content_bytes: Optional[str] = Field(None, alias="ContentBytes", description="Attachment content, base64-encoded. User should encode this parameter to base64.", examples=["VGhpcyBpcyBhIHNhbXBsZSBmaWxlLg=="])
    sensitivity: Optional[SensitivityEnum] = Field(None, alias="Sensitivity", description="Sensitivity level of the email.", examples=["Confidential"])
    reply_to: Optional[str] = Field(None, alias="ReplyTo", description="The email addresses to use when replying.", examples=["replyto@example.com"])
    importance: Optional[ImportanceEnum] = Field(None, alias="Importance", description="Importance of the email.", examples=["High"])
    message_id: Optional[str] = Field(None, alias="messageId", description="Message Id if updating an existing draft (optional).", examples=["AAMkAGI2..."])
    draft_type: Optional[str] = Field(None, alias="draftType", description="Draft type, for internal tracking (optional).", examples=["new"])
    comment: Optional[str] = Field(None, alias="comment", description="Comment on the draft message.", examples=["Please review before sending."])

    class Config:
        populate_by_name = True


class DraftEmailMessageResponse(BaseModel):
    """Response model for draft_email_message tool."""
    internet_message_id: Optional[str] = Field(None, alias="InternetMessageId", description="The RFC2822 Internet message ID.")
    body_preview: Optional[str] = Field(None, alias="BodyPreview", description="Preview of the message body.")
    id: Optional[str] = Field(None, alias="Id", description="Unique identifier of the draft message.")
    conversation_id: Optional[str] = Field(None, alias="ConversationId", description="ID of the conversation the email belongs to.")
    has_attachments: Optional[bool] = Field(None, alias="HasAttachments", description="Indicates whether the message has attachments.")
    is_read: Optional[bool] = Field(None, alias="IsRead", description="Indicates whether the message has been read.")
    created_date_time: Optional[str] = Field(None, alias="CreatedDateTime", description="Date and time the draft was created.")
    received_date_time: Optional[str] = Field(None, alias="ReceivedDateTime", description="Date and time the message was received (if applicable).")
    last_modified_date_time: Optional[str] = Field(None, alias="LastModifiedDateTime", description="Date and time when the draft was last modified.")
    attachments: Optional[list] = Field(None, alias="Attachments", description="List of attachments on the draft message.")
    to_recipients: Optional[list] = Field(None, alias="ToRecipients", description="List of To recipients.")
    cc_recipients: Optional[list] = Field(None, alias="CcRecipients", description="List of CC recipients.")
    bcc_recipients: Optional[list] = Field(None, alias="BccRecipients", description="List of BCC recipients.")
    reply_to: Optional[list] = Field(None, alias="ReplyTo", description="Addresses to use for replying.")
    subject: Optional[str] = Field(None, alias="Subject", description="Email subject.")
    body: Optional[dict] = Field(None, alias="Body", description="Message body as ItemBody object.")
    from_address: Optional[dict] = Field(None, alias="From", description="Sender's email information.")
    importance: Optional[ImportanceEnum] = Field(None, alias="Importance", description="Message importance.")

    class Config:
        populate_by_name = True


class DraftEmailMessageTool(Tool):
    """Create a draft email message."""

    @property
    def name(self) -> str:
        return "draft_email_message"

    @property
    def description(self) -> str:
        return (
            "Drafts an email message for later sending, allowing the user to specify recipients, subject, body, and attachments. "
            "This operation saves the message as a draft rather than sending it immediately, enabling users to further edit or "
            "review the message before dispatch. Attachments must be provided in base64 encoding as per system requirements. "
            "The draft can later be retrieved, updated, or sent."
        )

    @property
    def request_model(self):
        return DraftEmailMessageRequest

    @property
    def output_model(self):
        return DraftEmailMessageResponse

    async def run(self, db: InMemoryDatabase, request: DraftEmailMessageRequest) -> DraftEmailMessageResponse:
        """Create or update a draft email message."""
        now = datetime.now()
        
        # Check if updating existing draft
        if request.message_id:
            messages = db.get_all(GraphClientReceiveMessage)
            existing_draft = None
            for msg in messages:
                if msg.id == request.message_id and msg.folder_path == "Drafts":
                    existing_draft = msg
                    break
            
            if not existing_draft:
                raise Tool.ExecutionError(f"Draft with messageId '{request.message_id}' not found")
            
            # Update existing draft
            message = existing_draft
            message.subject = request.subject
            message.body = request.body
            message.to_recipients = request.to
            message.cc_recipients = request.cc
            message.bcc_recipients = request.bcc
            message.reply_to = request.reply_to
            # Note: GraphClientReceiveMessage doesn't have last_modified_date_time field
            # Using received_date_time to track when draft was last modified
            message.received_date_time = now
            
            if request.importance is not None:
                message.importance = request.importance
            
            # Update attachments if provided
            if request.name and request.content_bytes:
                attachment = GraphClientReceiveFileAttachment(
                    id=f"att{len(message.attachments or []) + 1}",
                    name=request.name,
                    content_bytes=request.content_bytes,
                    content_type="application/octet-stream",
                    size=len(request.content_bytes) if request.content_bytes else 0,
                    is_inline=False,
                    last_modified_date_time=now,
                )
                if message.attachments:
                    message.attachments.append(attachment)
                else:
                    message.attachments = [attachment]
                message.has_attachments = True
            
            db.update(message)
        else:
            # Create new draft
            message_id = f"AAMkAGI2{str(uuid.uuid4()).replace('-', '')[:32]}"
            internet_message_id = f"<CA+{str(uuid.uuid4()).replace('-', '')[:8]}@example.com>"
            conversation_id = f"AAQkAGI2{str(uuid.uuid4()).replace('-', '')[:32]}"
            
            # Use importance directly (Pydantic validates it)
            importance = request.importance
            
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
                    last_modified_date_time=now,
                )
                attachments.append(attachment)
                has_attachments = True
            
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
                received_date_time=now,
                is_read=False,
                attachments=attachments if attachments else None,
                is_html=True,
                sensitivity_label_info=None,
                folder_path="Drafts",
                mailbox_address=None,
            )
            
            db.create(message)
        
        # Format response
        to_recipients_list = [
            {"EmailAddress": {"Address": email.strip()}}
            for email in (message.to_recipients or "").split(",") if email.strip()
        ]
        cc_recipients_list = [
            {"EmailAddress": {"Address": email.strip()}}
            for email in (message.cc_recipients or "").split(",") if message.cc_recipients and email.strip()
        ]
        bcc_recipients_list = [
            {"EmailAddress": {"Address": email.strip()}}
            for email in (message.bcc_recipients or "").split(",") if message.bcc_recipients and email.strip()
        ]
        reply_to_list = [
            {"EmailAddress": {"Address": email.strip()}}
            for email in (message.reply_to or "").split(",") if message.reply_to and email.strip()
        ]
        
        attachments_list = []
        if message.attachments:
            attachments_list = [
                {
                    "Name": att.name,
                    "ContentBytes": att.content_bytes,
                }
                for att in message.attachments
            ]
        
        return DraftEmailMessageResponse(
            internet_message_id=message.internet_message_id,
            body_preview=message.body_preview,
            id=message.id,
            conversation_id=message.conversation_id,
            has_attachments=message.has_attachments,
            is_read=message.is_read,
            created_date_time=message.received_date_time.isoformat() if message.received_date_time else None,
            received_date_time=message.received_date_time.isoformat() if message.received_date_time else None,
            last_modified_date_time=now.isoformat(),
            attachments=attachments_list,
            to_recipients=to_recipients_list,
            cc_recipients=cc_recipients_list,
            bcc_recipients=bcc_recipients_list,
            reply_to=reply_to_list,
            subject=message.subject,
            body={"Content": message.body, "ContentType": "HTML"},
            from_address={"EmailAddress": {"Address": message.from_address}} if message.from_address else None,
            importance=message.importance,
        )

