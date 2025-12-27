from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage, ImportanceEnum


class MoveEmailV2Request(BaseModel):
    """Request model for move_email_v2 tool."""
    message_id: str = Field(..., alias="messageId", description="ID of the email to be moved.", examples=["AAMkAGI2..."])
    folder_path: str = Field(..., alias="folderPath", description="Target folder path for moving the email.", examples=["Archive/2024"])
    mailbox_address: Optional[str] = Field(None, alias="mailboxAddress", description="Address of the shared mailbox to move mail from.", examples=["sharedmailbox@example.com"])

    class Config:
        populate_by_name = True


class MoveEmailV2Response(BaseModel):
    """Response model for move_email_v2 tool."""
    from_address: Optional[str] = Field(None, alias="from", description="The mailbox owner and sender of the message.")
    to_recipients: Optional[str] = Field(None, alias="toRecipients", description="The recipients for the message.")
    cc_recipients: Optional[str] = Field(None, alias="ccRecipients", description="CC recipient list.")
    bcc_recipients: Optional[str] = Field(None, alias="bccRecipients", description="BCC recipient list.")
    reply_to: Optional[str] = Field(None, alias="replyTo", description="Reply-to addresses.")
    subject: Optional[str] = Field(None, description="Email subject.")
    body: Optional[str] = Field(None, description="Email body.")
    importance: Optional[ImportanceEnum] = Field(None, description="Email importance.")
    body_preview: Optional[str] = Field(None, alias="bodyPreview", description="Preview of the email body.")
    has_attachments: Optional[bool] = Field(None, alias="hasAttachments", description="Indicates if the message has attachments.")
    id: Optional[str] = Field(None, description="Unique identifier of the moved message.")
    internet_message_id: Optional[str] = Field(None, alias="internetMessageId", description="Internet message ID.")
    conversation_id: Optional[str] = Field(None, alias="conversationId", description="ID of the conversation.")
    received_date_time: Optional[str] = Field(None, alias="receivedDateTime", description="Date and time received.")
    is_read: Optional[bool] = Field(None, alias="isRead", description="Is the email read.")
    attachments: Optional[list] = Field(None, description="Attachments, if any.")
    is_html: Optional[bool] = Field(None, alias="isHtml", description="Is the body HTML.")
    sensitivity_label_info: Optional[list] = Field(None, alias="sensitivityLabelInfo", description="Sensitivity label information, if any.")

    class Config:
        populate_by_name = True


class MoveEmailV2Tool(Tool):
    """Move an email to a different folder within the mailbox."""

    @property
    def name(self) -> str:
        return "move_email_v2"

    @property
    def description(self) -> str:
        return (
            "Moves a specified email to a target folder within the same mailbox or shared mailbox. This is commonly used "
            "to organize messages, automate mailbox rules, or archive emails into proper folders. The email is identified "
            "by its unique ID, and the folder path must exist and be specified."
        )

    @property
    def request_model(self):
        return MoveEmailV2Request

    @property
    def output_model(self):
        return MoveEmailV2Response

    async def run(self, db: InMemoryDatabase, request: MoveEmailV2Request) -> MoveEmailV2Response:
        """Move an email to a different folder."""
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
        
        # Move to new folder
        message.folder_path = request.folder_path
        db.update(message)
        
        # Format response
        attachments_list = []
        if message.attachments:
            attachments_list = [
                {
                    "id": att.id,
                    "name": att.name,
                    "contentBytes": att.content_bytes,
                    "contentType": att.content_type,
                    "size": att.size,
                    "isInline": att.is_inline,
                    "lastModifiedDateTime": att.last_modified_date_time.isoformat() if att.last_modified_date_time else None,
                    "contentId": att.content_id,
                }
                for att in message.attachments
            ]
        
        sensitivity_label_info_list = []
        if message.sensitivity_label_info:
            sensitivity_label_info_list = [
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
        
        return MoveEmailV2Response(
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
            attachments=attachments_list,
            is_html=message.is_html,
            sensitivity_label_info=sensitivity_label_info_list,
        )

