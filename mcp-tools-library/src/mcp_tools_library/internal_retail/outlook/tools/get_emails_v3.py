from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphClientReceiveMessage, ImportanceEnum


class GetEmailsV3Request(BaseModel):
    """Request model for get_emails_v3 tool."""
    folder_path: Optional[str] = Field(None, alias="folderPath", description="The mail folder to retrieve emails from (default: 'Inbox').", examples=["Inbox"])
    to: Optional[str] = Field(None, description="Recipient email addresses (semicolon-separated).", examples=["user@example.com"])
    cc: Optional[str] = Field(None, description="CC recipient email addresses (semicolon-separated).", examples=["ccuser@example.com"])
    to_or_cc: Optional[str] = Field(None, alias="toOrCc", description="To or CC recipient email addresses (semicolon-separated).", examples=["another@example.com"])
    from_address: Optional[str] = Field(None, alias="from", description="Sender email addresses (semicolon-separated).", examples=["sender@example.com"])
    importance: Optional[ImportanceEnum] = Field(None, description="Email importance (Any, High, Normal, Low).", examples=["High"])
    fetch_only_with_attachment: Optional[bool] = Field(None, alias="fetchOnlyWithAttachment", description="If true, only emails with attachments are returned.", examples=[False])
    subject_filter: Optional[str] = Field(None, alias="subjectFilter", description="String to look for in the subject line.", examples=["Project"])
    fetch_only_unread: Optional[bool] = Field(None, alias="fetchOnlyUnread", description="If true, only unread emails are returned.", examples=[True])
    mailbox_address: Optional[str] = Field(None, alias="mailboxAddress", description="Address of the shared mailbox to retrieve mails from.", examples=["sharedmailbox@example.com"])
    include_attachments: Optional[bool] = Field(None, alias="includeAttachments", description="If true, attachment content will be included.", examples=[True])
    search_query: Optional[str] = Field(None, alias="searchQuery", description="Search query to filter emails.", examples=["invoice"])
    top: Optional[int] = Field(None, description="Maximum number of emails to retrieve (default: 10, max: 1000).", examples=[10])

    class Config:
        populate_by_name = True


class GetEmailsV3Response(BaseModel):
    """Response model for get_emails_v3 tool."""
    value: List[dict] = Field(..., description="List of received email messages.")


class GetEmailsV3Tool(Tool):
    """Retrieve a list of emails from a folder with advanced filters."""

    @property
    def name(self) -> str:
        return "get_emails_v3"

    @property
    def description(self) -> str:
        return (
            "Fetches a collection of emails from a specified folder using Graph API, supporting multiple filters "
            "such as recipient, sender, subject, importance, and search query. It can retrieve up to 1000 messages "
            "in one call and allows clients to control which emails are returned based on status or contents. "
            "Optionally includes attachments and supports shared mailboxes."
        )

    @property
    def request_model(self):
        return GetEmailsV3Request

    @property
    def output_model(self):
        return GetEmailsV3Response

    async def run(self, db: InMemoryDatabase, request: GetEmailsV3Request) -> GetEmailsV3Response:
        """Retrieve emails with filters."""
        messages = db.get_all(GraphClientReceiveMessage)
        
        # Apply filters
        filtered = []
        folder_path = request.folder_path or "Inbox"
        
        for msg in messages:
            # Folder filter
            if msg.folder_path != folder_path:
                continue
            
            # Mailbox filter
            if request.mailbox_address and msg.mailbox_address != request.mailbox_address:
                continue
            
            # To filter
            if request.to:
                to_list = [email.strip() for email in request.to.split(";")]
                msg_to_list = [email.strip() for email in (msg.to_recipients or "").split(";") if email.strip()]
                if not any(to_email in msg_to_list for to_email in to_list):
                    continue
            
            # CC filter
            if request.cc:
                cc_list = [email.strip() for email in request.cc.split(";")]
                msg_cc_list = [email.strip() for email in (msg.cc_recipients or "").split(";") if email.strip()]
                if not any(cc_email in msg_cc_list for cc_email in cc_list):
                    continue
            
            # ToOrCc filter
            if request.to_or_cc:
                to_or_cc_list = [email.strip() for email in request.to_or_cc.split(";")]
                msg_to_list = [email.strip() for email in (msg.to_recipients or "").split(";") if email.strip()]
                msg_cc_list = [email.strip() for email in (msg.cc_recipients or "").split(";") if email.strip()]
                combined = msg_to_list + msg_cc_list
                if not any(email in combined for email in to_or_cc_list):
                    continue
            
            # From filter
            if request.from_address:
                from_list = [email.strip() for email in request.from_address.split(";")]
                if msg.from_address not in from_list:
                    continue
            
            # Importance filter
            if request.importance:
                if not msg.importance or msg.importance != request.importance:
                    continue
            
            # Attachment filter
            if request.fetch_only_with_attachment:
                if not msg.has_attachments:
                    continue
            
            # Subject filter
            if request.subject_filter:
                if not msg.subject or request.subject_filter.lower() not in msg.subject.lower():
                    continue
            
            # Unread filter
            if request.fetch_only_unread:
                if msg.is_read:
                    continue
            
            # Search query filter
            if request.search_query:
                query_lower = request.search_query.lower()
                searchable_text = f"{msg.subject or ''} {msg.body or ''} {msg.body_preview or ''}".lower()
                if query_lower not in searchable_text:
                    continue
            
            filtered.append(msg)
        
        # Sort by received date (newest first)
        filtered.sort(key=lambda x: x.received_date_time or datetime.min, reverse=True)
        
        # Apply top limit
        top = request.top or 10
        if top > 1000:
            top = 1000
        filtered = filtered[:top]
        
        # Convert to response format
        result = []
        for msg in filtered:
            msg_dict = {
                "id": msg.id,
                "from": msg.from_address,
                "toRecipients": msg.to_recipients,
                "ccRecipients": msg.cc_recipients,
                "bccRecipients": msg.bcc_recipients,
                "replyTo": msg.reply_to,
                "subject": msg.subject,
                "body": msg.body if request.include_attachments else None,
                "importance": msg.importance.value if msg.importance else None,
                "bodyPreview": msg.body_preview,
                "hasAttachments": msg.has_attachments,
                "internetMessageId": msg.internet_message_id,
                "conversationId": msg.conversation_id,
                "receivedDateTime": msg.received_date_time.isoformat() if msg.received_date_time else None,
                "isRead": msg.is_read,
                "isHtml": msg.is_html,
            }
            
            # Include attachments if requested
            if request.include_attachments and msg.attachments:
                msg_dict["attachments"] = [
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
                    for att in msg.attachments
                ]
            else:
                msg_dict["attachments"] = []
            
            # Include sensitivity labels if present
            if msg.sensitivity_label_info:
                msg_dict["sensitivityLabelInfo"] = [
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
                    for label in msg.sensitivity_label_info
                ]
            else:
                msg_dict["sensitivityLabelInfo"] = []
            
            result.append(msg_dict)
        
        return GetEmailsV3Response(value=result)

