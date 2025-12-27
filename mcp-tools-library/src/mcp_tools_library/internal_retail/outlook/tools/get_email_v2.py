from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage, ImportanceEnum


class GetEmailV2Request(BaseModel):
    """Request model for get_email_v2 tool."""
    message_id: str = Field(..., alias="messageId", description="Unique identifier of the email to retrieve.", examples=["AAMkAGI2..."])
    mailbox_address: Optional[str] = Field(None, alias="mailboxAddress", description="Address of the shared mailbox to retrieve mail from.", examples=["sharedmailbox@example.com"])
    include_attachments: Optional[bool] = Field(None, alias="includeAttachments", description="If true, include attachments content in the response.", examples=[True])
    internet_message_id: Optional[str] = Field(None, alias="internetMessageId", description="RFC2822 Internet message ID.", examples=["<CA+54321@example.com>"])
    extract_sensitivity_label: Optional[bool] = Field(None, alias="extractSensitivityLabel", description="Select if you want to extract Sensitivity label information.", examples=[False])
    fetch_sensitivity_label_metadata: Optional[bool] = Field(None, alias="fetchSensitivityLabelMetadata", description="If true, fetch sensitivity label metadata associated with the label.", examples=[True])

    class Config:
        populate_by_name = True


class GetEmailV2Response(BaseModel):
    """Response model for get_email_v2 tool."""
    from_address: Optional[str] = Field(None, alias="from", description="The mailbox owner and sender of the message.")
    to_recipients: Optional[str] = Field(None, alias="toRecipients", description="Semicolon-separated list of recipient email addresses.")
    cc_recipients: Optional[str] = Field(None, alias="ccRecipients", description="Semicolon-separated list of CC recipient email addresses.")
    bcc_recipients: Optional[str] = Field(None, alias="bccRecipients", description="Semicolon-separated list of BCC recipient email addresses.")
    reply_to: Optional[str] = Field(None, alias="replyTo", description="Semicolon-separated list of reply-to addresses.")
    subject: Optional[str] = Field(None, description="Subject of the message.")
    body: Optional[str] = Field(None, description="Body content of the email.")
    importance: Optional[ImportanceEnum] = Field(None, description="Message importance.")
    body_preview: Optional[str] = Field(None, alias="bodyPreview", description="Preview snippet of the message body.")
    has_attachments: Optional[bool] = Field(None, alias="hasAttachments", description="Indicates if there are attachments.")
    id: Optional[str] = Field(None, description="Unique identifier of the message.")
    internet_message_id: Optional[str] = Field(None, alias="internetMessageId", description="RFC2822 Internet message ID.")
    conversation_id: Optional[str] = Field(None, alias="conversationId", description="ID of the conversation the email belongs to.")
    received_date_time: Optional[str] = Field(None, alias="receivedDateTime", description="Time the message was received.")
    is_read: Optional[bool] = Field(None, alias="isRead", description="Whether the message is marked as read.")
    attachments: Optional[list] = Field(None, description="List of attached files.")
    is_html: Optional[bool] = Field(None, alias="isHtml", description="Whether the message body is in HTML format.")
    sensitivity_label_info: Optional[list] = Field(None, alias="sensitivityLabelInfo", description="Sensitivity label information associated with the message.")

    class Config:
        populate_by_name = True


class GetEmailV2Tool(Tool):
    """Retrieve an email message by its unique ID."""

    @property
    def name(self) -> str:
        return "get_email_v2"

    @property
    def description(self) -> str:
        return (
            "Gets the details and content of a single email specified by its unique identifier. "
            "This function can optionally include attachments, sensitivity labels, and other metadata. "
            "It is essential for applications needing to display or process a specific message, including all related content, recipients, and attachments."
        )

    @property
    def request_model(self):
        return GetEmailV2Request

    @property
    def output_model(self):
        return GetEmailV2Response

    async def run(self, db: InMemoryDatabase, request: GetEmailV2Request) -> GetEmailV2Response:
        """Retrieve an email by ID."""
        messages = db.get_all(GraphClientReceiveMessage)
        
        # Find message by ID or internet message ID
        message = None
        for msg in messages:
            if msg.id == request.message_id:
                message = msg
                break
            if request.internet_message_id and msg.internet_message_id == request.internet_message_id:
                message = msg
                break
        
        if not message:
            raise Tool.ExecutionError(f"Email with messageId '{request.message_id}' not found")
        
        # Filter by mailbox if specified
        if request.mailbox_address and message.mailbox_address != request.mailbox_address:
            raise Tool.ExecutionError(f"Email not found in mailbox '{request.mailbox_address}'")
        
        # Prepare attachments
        attachments = None
        if request.include_attachments and message.attachments:
            attachments = [
                {
                    "id": att.id,
                    "name": att.name,
                    "contentBytes": att.content_bytes if request.include_attachments else None,
                    "contentType": att.content_type,
                    "size": att.size,
                    "isInline": att.is_inline,
                    "lastModifiedDateTime": att.last_modified_date_time.isoformat() if att.last_modified_date_time else None,
                    "contentId": att.content_id,
                }
                for att in message.attachments
            ]
        
        # Prepare sensitivity label info
        sensitivity_label_info = None
        if request.extract_sensitivity_label or request.fetch_sensitivity_label_metadata:
            if message.sensitivity_label_info:
                sensitivity_label_info = [
                    {
                        "sensitivityLabelId": label.sensitivity_label_id,
                        "name": label.name,
                        "displayName": label.display_name,
                        "tooltip": label.tooltip,
                        "priority": label.priority,
                        "color": label.color,
                        "isEncrypted": label.is_encrypted,
                        "isEnabled": label.is_enabled,
                        "isParent": label.is_parent,
                        "parentSensitivityLabelId": label.parent_sensitivity_label_id,
                    }
                    for label in message.sensitivity_label_info
                ]
        
        return GetEmailV2Response(
            from_address=message.from_address,
            to_recipients=message.to_recipients,
            cc_recipients=message.cc_recipients,
            bcc_recipients=message.bcc_recipients,
            reply_to=message.reply_to,
            subject=message.subject,
            body=message.body,
            importance=message.importance,
            body_preview=message.body_preview,
            has_attachments=message.has_attachments,
            id=message.id,
            internet_message_id=message.internet_message_id,
            conversation_id=message.conversation_id,
            received_date_time=message.received_date_time.isoformat() if message.received_date_time else None,
            is_read=message.is_read,
            attachments=attachments,
            is_html=message.is_html,
            sensitivity_label_info=sensitivity_label_info,
        )

