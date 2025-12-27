from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


# ==============================
# ENUMS
# ==============================

class TableName(str, Enum):
    """Enum of valid table names in Jira."""
    TICKETS = "Tickets"
    USERS = "Users"
    COMMENTS = "Comments"
    WATCHERS = "Watchers"
    ISSUE_LINKS = "IssueLinks"
    FULFILLMENTS = "Fulfillments"
    ATTACHMENTS = "Attachments"


class TicketCategoryEnum(str, Enum):
    network_vpn = "Network/VPN"
    access = "Access"
    mfa = "MFA"
    vpn = "VPN"
    hardware = "Hardware"
    endpoint_admin = "Endpoint/Admin"
    access_review = "Access Review"


class TicketTypeEnum(str, Enum):
    incident = "incident"
    request = "request"
    change = "change"


class TicketPriorityEnum(str, Enum):
    p3 = "P3"


class TicketStatusEnum(str, Enum):
    new = "New"
    open = "Open"
    in_progress = "In Progress"
    logged = "Logged"
    scheduled = "Scheduled"


# ==============================
# CORE MODELS
# ==============================

class TableList(BaseModel):
    """List of available logical tables (entities) in the Jira connector."""
    value: List[str] = Field(
        ...,
        description="Array of table names (e.g., Tickets, Users)."
    )


class Item(BaseModel):
    """Generic item record returned from a Jira table."""
    dynamicProperties: Optional[Dict[str, Any]] = Field(
        None,
        description="All fields for the item as key/value pairs, based on table schema."
    )


class Ticket(BaseModel):
    """Ticket record from Jira."""
    ticket_id: str = Field(..., description="Unique ticket identifier (e.g., TCK-12345).")
    project_key: Optional[str] = Field(None, description="Project key for the ticket (e.g., ITSM).")
    issue_type: Optional[TicketTypeEnum] = Field(None, description="Type of ticket (incident/request/change).")
    category: Optional[TicketCategoryEnum] = Field(None, description="Ticket category (e.g., Network/VPN, Hardware, Endpoint/Admin, Access, MFA, Access Review).")
    summary: Optional[str] = Field(None, description="Short summary/title.")
    description: Optional[str] = Field(None, description="Detailed description/body.")
    requester_id: Optional[str] = Field(None, description="Requester (employee) id.")
    reporter_id: Optional[str] = Field(None, description="Reporter user id.")
    assignee_id: Optional[str] = Field(None, description="Assignee user id.")
    priority: Optional[TicketPriorityEnum] = Field(None, description="Priority code (e.g., P3).")
    status: Optional[TicketStatusEnum] = Field(None, description="Workflow status.")
    resolution: Optional[str] = Field(None, description="Resolution value when closed.")
    labels: Optional[List[str]] = Field(None, description="Labels/tags array.")
    created_at: Optional[datetime] = Field(None, description="Created timestamp (ISO-8601).")
    updated_at: Optional[datetime] = Field(None, description="Last updated timestamp (ISO-8601).")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.ticket_id


class User(BaseModel):
    """Jira user record."""
    user_id: str = Field(..., description="Unique user id.")
    email: str = Field(..., description="User email.")
    display_name: Optional[str] = Field(None, description="Display name.")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.user_id


class Comment(BaseModel):
    """Comment record from Jira."""
    comment_id: str = Field(..., description="Unique comment identifier.")
    ticket_id: str = Field(..., description="Parent ticket id.")
    body: str = Field(..., description="Comment body text (may include formatting).")
    author_id: Optional[str] = Field(None, description="User id of the author.")
    created_at: Optional[datetime] = Field(None, description="Created timestamp (ISO-8601).")
    updated_at: Optional[datetime] = Field(None, description="Last updated timestamp (ISO-8601).")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.comment_id


class Watcher(BaseModel):
    """Watcher record from Jira."""
    id: str = Field(..., description="Synthetic id for the watcher row.")
    ticket_id: str = Field(..., description="Ticket id being watched.")
    user_id: str = Field(..., description="User id of watcher.")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.id


class IssueLink(BaseModel):
    """IssueLink record from Jira."""
    id: str = Field(..., description="Synthetic id for the link row.")
    ticket_id: str = Field(..., description="Source ticket id.")
    linked_ticket_id: str = Field(..., description="Target/related ticket id.")
    link_type: Optional[str] = Field(None, description="Type of relationship (e.g., relates, blocks, duplicates).")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.id


class Fulfillment(BaseModel):
    """Fulfillment record from Jira."""
    ticket_id: str = Field(..., description="Ticket id.")
    shipment_tracking: Optional[str] = Field(None, description="Shipment tracking number (hardware workflows).")
    assigned_device_id: Optional[str] = Field(None, description="Device id associated to the ticket.")
    pickup_window_start: Optional[datetime] = Field(None, alias="pickup_window.start", description="Pickup window start (ISO-8601).")
    pickup_window_end: Optional[datetime] = Field(None, alias="pickup_window.end", description="Pickup window end (ISO-8601).")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.ticket_id


class Attachment(BaseModel):
    """Attachment record from Jira."""
    attachment_id: str = Field(..., description="Unique attachment identifier.")
    ticket_id: str = Field(..., description="Parent ticket id.")
    file_name: str = Field(..., description="Name of the file.")
    url: str = Field(..., description="URL to the stored attachment.")
    uploaded_by: Optional[str] = Field(None, description="User id or email who uploaded.")
    uploaded_at: Optional[datetime] = Field(None, description="Upload timestamp (ISO-8601).")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.attachment_id


# === CREATE INPUT MODELS ===

class TicketCreateInput(BaseModel):
    """Input schema for creating a ticket."""
    project_key: Optional[str] = Field(None, description="Project key for the ticket (e.g., ITSM).", examples=["ITSM"])
    issue_type: Optional[TicketTypeEnum] = Field(None, description="Type of ticket (incident/request/change).", examples=["incident"])
    category: Optional[TicketCategoryEnum] = Field(None, description="Ticket category.", examples=["Network/VPN"])
    summary: Optional[str] = Field(None, description="Ticket summary.", examples=["Linux VPN client request"])
    description: Optional[str] = Field(None, description="Ticket description.", examples=["email body..."])
    requester_id: Optional[str] = Field(None, description="Requester (employee) id.", examples=["EMP-00001"])
    reporter_id: Optional[str] = Field(None, description="Reporter user id.", examples=["USR-001"])
    assignee_id: Optional[str] = Field(None, description="Assignee user id.", examples=["USR-002"])
    priority: Optional[TicketPriorityEnum] = Field(None, description="Ticket priority.", examples=["P3"])
    status: Optional[TicketStatusEnum] = Field(None, description="Ticket status.", examples=["New"])
    resolution: Optional[str] = Field(None, description="Resolution value when closed.", examples=["Fixed"])
    labels: Optional[List[str]] = Field(None, description="Labels/tags array.", examples=[["urgent", "vpn"]])


class UserCreateInput(BaseModel):
    """Input schema for creating a user."""
    email: str = Field(..., description="User email address.", examples=["user@example.com"])
    display_name: Optional[str] = Field(None, description="User display name.", examples=["John Doe"])


# === UPDATE INPUT MODELS ===

class TicketUpdateInput(BaseModel):
    """Input schema for updating a ticket."""
    project_key: Optional[str] = Field(None, description="Project key for the ticket (e.g., ITSM).", examples=["ITSM"])
    issue_type: Optional[TicketTypeEnum] = Field(None, description="Type of ticket (incident/request/change).", examples=["incident"])
    category: Optional[TicketCategoryEnum] = Field(None, description="Ticket category.", examples=["Network/VPN"])
    summary: Optional[str] = Field(None, description="Ticket summary.", examples=["Updated summary"])
    description: Optional[str] = Field(None, description="Ticket description.", examples=["Updated description"])
    requester_id: Optional[str] = Field(None, description="Requester (employee) id.", examples=["EMP-00001"])
    reporter_id: Optional[str] = Field(None, description="Reporter user id.", examples=["USR-001"])
    assignee_id: Optional[str] = Field(None, description="Assignee user id.", examples=["USR-002"])
    priority: Optional[TicketPriorityEnum] = Field(None, description="Ticket priority.", examples=["P3"])
    status: Optional[TicketStatusEnum] = Field(None, description="Ticket status.", examples=["In Progress"])
    resolution: Optional[str] = Field(None, description="Resolution value when closed.", examples=["Fixed"])
    labels: Optional[List[str]] = Field(None, description="Labels/tags array.", examples=[["urgent", "vpn"]])


class UserUpdateInput(BaseModel):
    """Input schema for updating a user."""
    email: Optional[str] = Field(None, description="User email address.", examples=["user@example.com"])
    display_name: Optional[str] = Field(None, description="User display name.", examples=["John Doe Updated"])


class CommentCreateInput(BaseModel):
    """Input schema for creating a comment."""
    ticket_id: str = Field(..., description="Parent ticket id.", examples=["TCK-001"])
    body: str = Field(..., description="Comment body text (may include formatting).", examples=["This is a comment"])
    author_id: Optional[str] = Field(None, description="User id of the author.", examples=["USR-001"])


class CommentUpdateInput(BaseModel):
    """Input schema for updating a comment."""
    body: Optional[str] = Field(None, description="Comment body text (may include formatting).", examples=["Updated comment"])
    author_id: Optional[str] = Field(None, description="User id of the author.", examples=["USR-001"])


class WatcherCreateInput(BaseModel):
    """Input schema for creating a watcher."""
    ticket_id: str = Field(..., description="Ticket id being watched.", examples=["TCK-001"])
    user_id: str = Field(..., description="User id of watcher.", examples=["USR-001"])


class IssueLinkCreateInput(BaseModel):
    """Input schema for creating an issue link."""
    ticket_id: str = Field(..., description="Source ticket id.", examples=["TCK-001"])
    linked_ticket_id: str = Field(..., description="Target/related ticket id.", examples=["TCK-002"])
    link_type: Optional[str] = Field(None, description="Type of relationship (e.g., relates, blocks, duplicates).", examples=["relates"])


class IssueLinkUpdateInput(BaseModel):
    """Input schema for updating an issue link."""
    link_type: Optional[str] = Field(None, description="Type of relationship (e.g., relates, blocks, duplicates).", examples=["blocks"])


class FulfillmentCreateInput(BaseModel):
    """Input schema for creating a fulfillment."""
    ticket_id: str = Field(..., description="Ticket id.", examples=["TCK-001"])
    shipment_tracking: Optional[str] = Field(None, description="Shipment tracking number (hardware workflows).", examples=["TRACK-123"])
    assigned_device_id: Optional[str] = Field(None, description="Device id associated to the ticket.", examples=["DEV-001"])
    pickup_window_start: Optional[datetime] = Field(None, alias="pickup_window.start", description="Pickup window start (ISO-8601).", examples=["2025-01-15T10:00:00"])
    pickup_window_end: Optional[datetime] = Field(None, alias="pickup_window.end", description="Pickup window end (ISO-8601).", examples=["2025-01-15T12:00:00"])


class FulfillmentUpdateInput(BaseModel):
    """Input schema for updating a fulfillment."""
    shipment_tracking: Optional[str] = Field(None, description="Shipment tracking number (hardware workflows).", examples=["TRACK-123"])
    assigned_device_id: Optional[str] = Field(None, description="Device id associated to the ticket.", examples=["DEV-001"])
    pickup_window_start: Optional[datetime] = Field(None, alias="pickup_window.start", description="Pickup window start (ISO-8601).", examples=["2025-01-15T10:00:00"])
    pickup_window_end: Optional[datetime] = Field(None, alias="pickup_window.end", description="Pickup window end (ISO-8601).", examples=["2025-01-15T12:00:00"])


class AttachmentCreateInput(BaseModel):
    """Input schema for creating an attachment."""
    ticket_id: str = Field(..., description="Parent ticket id.", examples=["TCK-001"])
    file_name: str = Field(..., description="Name of the file.", examples=["document.pdf"])
    url: str = Field(..., description="URL to the stored attachment.", examples=["https://example.com/attachments/doc.pdf"])
    uploaded_by: Optional[str] = Field(None, description="User id or email who uploaded.", examples=["USR-001"])


class AttachmentUpdateInput(BaseModel):
    """Input schema for updating an attachment."""
    file_name: Optional[str] = Field(None, description="Name of the file.", examples=["document.pdf"])
    url: Optional[str] = Field(None, description="URL to the stored attachment.", examples=["https://example.com/attachments/doc.pdf"])
    uploaded_by: Optional[str] = Field(None, description="User id or email who uploaded.", examples=["USR-001"])


# === FILTER MODELS FOR UPDATE ===

class TicketFilter(BaseModel):
    """Filter model for identifying a ticket."""
    ticket_id: str = Field(..., description="Ticket ID.", examples=["TCK-001"])


class UserFilter(BaseModel):
    """Filter model for identifying a user."""
    user_id: str = Field(..., description="User ID.", examples=["USR-001"])


class CommentFilter(BaseModel):
    """Filter model for identifying a comment."""
    comment_id: str = Field(..., description="Comment ID.", examples=["CMT-001"])


class WatcherFilter(BaseModel):
    """Filter model for identifying a watcher."""
    id: str = Field(..., description="Watcher ID.", examples=["WAT-001"])


class IssueLinkFilter(BaseModel):
    """Filter model for identifying an issue link."""
    id: str = Field(..., description="Issue link ID.", examples=["LNK-001"])


class FulfillmentFilter(BaseModel):
    """Filter model for identifying a fulfillment."""
    ticket_id: str = Field(..., description="Ticket ID.", examples=["TCK-001"])


class AttachmentFilter(BaseModel):
    """Filter model for identifying an attachment."""
    attachment_id: str = Field(..., description="Attachment ID.", examples=["ATT-001"])


__all__ = [
    "TableList",
    "Item",
    "Ticket",
    "User",
    "Comment",
    "Watcher",
    "IssueLink",
    "Fulfillment",
    "Attachment",
    "TableName",
    "TicketCategoryEnum",
    "TicketTypeEnum",
    "TicketPriorityEnum",
    "TicketStatusEnum",
    "TicketCreateInput",
    "UserCreateInput",
    "CommentCreateInput",
    "WatcherCreateInput",
    "IssueLinkCreateInput",
    "FulfillmentCreateInput",
    "AttachmentCreateInput",
    "TicketUpdateInput",
    "UserUpdateInput",
    "CommentUpdateInput",
    "IssueLinkUpdateInput",
    "FulfillmentUpdateInput",
    "AttachmentUpdateInput",
    "TicketFilter",
    "UserFilter",
    "CommentFilter",
    "WatcherFilter",
    "IssueLinkFilter",
    "FulfillmentFilter",
    "AttachmentFilter",
]
