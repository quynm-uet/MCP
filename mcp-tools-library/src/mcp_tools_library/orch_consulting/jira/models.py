"""Data models for Jira Service Management."""

from enum import Enum
from typing import ClassVar, Optional, List

from pydantic import BaseModel, Field


class TicketType(str, Enum):
    """Type of Jira ticket."""

    INCIDENT = "Incident"
    SERVICE_REQUEST = "Service Request"
    CHANGE_REQUEST = "Change Request"
    PROBLEM = "Problem"


class TicketCategory(str, Enum):
    """Ticket category for classification."""

    HARDWARE = "Hardware"
    SOFTWARE = "Software"
    ACCESS = "Access"
    FACILITY = "Facility"
    NETWORK = "Network"


class TicketStatus(str, Enum):
    """Current ticket workflow status."""

    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    WAITING_CUSTOMER = "Waiting for Customer"
    WAITING_VENDOR = "Waiting for Vendor"
    RESOLVED = "Resolved"
    CLOSED = "Closed"
    CANCELLED = "Cancelled"


class Priority(str, Enum):
    """Ticket priority level."""

    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class TableList(BaseModel):
    """List of available tables in Jira Service Management."""

    tables: List[str] = Field(default=["Tickets", "HardwareAssets"])


class Ticket(BaseModel):
    """IT service ticket for incidents and requests."""

    table_name: ClassVar[str] = "tickets"

    ticket_id: str = Field(..., description="Unique ticket identifier")
    ticket_type: TicketType = Field(..., description="Ticket type")
    category: Optional[TicketCategory] = Field(None, description="Ticket category")
    project: Optional[str] = Field(None, description="Jira project key")
    summary: str = Field(..., description="Brief ticket summary/title")
    description: Optional[str] = Field(None, description="Detailed ticket description")
    priority: Optional[Priority] = Field(None, description="Priority level")
    requester_employee_id: Optional[str] = Field(None, description="Requester employee ID")
    assigned_to: Optional[str] = Field(None, description="Assigned IT staff employee ID")
    status: TicketStatus = Field(..., description="Current status")
    due_date: Optional[str] = Field(None, description="Target resolution date (ISO format)")
    labels: Optional[List[str]] = Field(None, description="Array of labels/tags")
    completed_date: Optional[str] = Field(None, description="Resolution date (ISO format)")
    depends_on: Optional[str] = Field(None, description="Dependent ticket ID")
    resolution_description: Optional[str] = Field(None, description="Resolution description")
    updated_at: Optional[str] = Field(None, description="Last update timestamp (ISO format)")

    def get_id(self) -> str:
        """Return the unique identifier for this ticket."""
        return self.ticket_id


class HardwareAsset(BaseModel):
    """Hardware asset inventory record."""

    table_name: ClassVar[str] = "hardwareassets"

    asset_id: str = Field(..., description="Unique asset identifier")
    serial_number: Optional[str] = Field(None, description="Manufacturer serial number")
    asset_tag: Optional[str] = Field(None, description="Company asset tag/barcode")
    model: Optional[str] = Field(None, description="Hardware model name")
    purchase_date: Optional[str] = Field(None, description="Purchase date (ISO format)")
    warranty_expiration: Optional[str] = Field(None, description="Warranty expiration date (ISO format)")
    assigned_to_employee_id: Optional[str] = Field(None, description="Employee ID of person assigned this asset")

    def get_id(self) -> str:
        """Return the unique identifier for this asset."""
        return self.asset_id


# Create Input Models for strict typing
class TicketCreateInput(BaseModel):
    """Input model for creating a new ticket."""
    
    ticket_type: TicketType = Field(..., description="Ticket type")
    category: Optional[TicketCategory] = Field(None, description="Ticket category")
    project: Optional[str] = Field(None, description="Jira project key")
    summary: str = Field(..., description="Brief ticket summary/title")
    description: Optional[str] = Field(None, description="Detailed ticket description")
    priority: Optional[Priority] = Field(None, description="Priority level")
    requester_employee_id: Optional[str] = Field(None, description="Requester employee ID")
    assigned_to: Optional[str] = Field(None, description="Assigned IT staff employee ID")
    status: Optional[TicketStatus] = Field(None, description="Current status")
    due_date: Optional[str] = Field(None, description="Target resolution date (ISO format)")
    labels: Optional[List[str]] = Field(None, description="Array of labels/tags")
    completed_date: Optional[str] = Field(None, description="Resolution date (ISO format)")
    depends_on: Optional[str] = Field(None, description="Dependent ticket ID")
    resolution_description: Optional[str] = Field(None, description="Resolution description")


class HardwareAssetCreateInput(BaseModel):
    """Input model for creating a new hardware asset."""
    
    serial_number: Optional[str] = Field(None, description="Manufacturer serial number")
    asset_tag: Optional[str] = Field(None, description="Company asset tag/barcode")
    model: Optional[str] = Field(None, description="Hardware model name")
    purchase_date: Optional[str] = Field(None, description="Purchase date (ISO format)")
    warranty_expiration: Optional[str] = Field(None, description="Warranty expiration date (ISO format)")
    assigned_to_employee_id: Optional[str] = Field(None, description="Employee ID of person assigned this asset")


class TableName(str, Enum):
    """Available table names in Jira Service Management."""
    
    TICKETS = "Tickets"
    HARDWARE_ASSETS = "HardwareAssets"
