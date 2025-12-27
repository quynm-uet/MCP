"""Data models for Salesforce CRM toolset.

Salesforce integration for corporate banking relationship management.
Manages accounts, contacts, employees, meetings, action items, and prospects.
"""

from enum import Enum
from typing import ClassVar, Optional, List
from pydantic import BaseModel, Field


# ==============================
# ENUMS
# ==============================

class MainSegmentEnum(str, Enum):
    """Client segment classification."""
    RETAIL = "Retail"
    MINING = "Mining"
    TELECOM = "Telecom"
    TECHNOLOGY = "Technology"
    OTHER = "Other"


class KYCStatusEnum(str, Enum):
    """KYC status values."""
    NOT_STARTED = "Not Started"
    IN_PROGRESS = "In Progress"
    APPROVED = "Approved"
    EXPIRED = "Expired"
    ON_HOLD = "On Hold"


class JobTitleEnum(str, Enum):
    """Employee job titles."""
    RELATIONSHIP_DIRECTOR = "Relationship Director"
    RELATIONSHIP_MANAGER = "Relationship Manager"
    RM_ASSOCIATE = "RM Associate"
    HEAD_OF_RELATIONSHIP_MANAGEMENT = "Head of Relationship Management"
    HEAD_OF_RISK_COMPLIANCE = "Head of Risk & Compliance"
    HEAD_OF_PRODUCT = "Head of Product"
    HEAD_OF_PORTFOLIO_STRATEGY_ANALYTICS = "Head of Portfolio Strategy & Analytics"
    HEAD_OF_MIDDLE_OFFICE_OPERATIONS = "Head of Middle Office Operations"
    MANAGER_CREDIT = "Manager, Credit"
    MANAGER_TREASURY = "Manager, Treasury"
    MANAGER_TRADE_FINANCE = "Manager, Trade Finance"
    MANAGER_PAYMENTS = "Manager, Payments"
    CREDIT_ANALYST = "Credit Analyst"
    TREASURY_ANALYST = "Treasury Analyst"
    RISK_ANALYST = "Risk Analyst"
    KYC_SPECIALIST = "KYC Specialist"
    COMPLIANCE_OFFICER = "Compliance Officer"
    MARKET_INTELLIGENCE_ANALYST = "Market Intelligence Analyst"
    PERFORMANCE_ANALYTICS_SPECIALIST = "Performance Analytics Specialist"
    ONBOARDING_SPECIALIST = "Onboarding Specialist"
    DOCUMENTATION_OPERATIONS_SPECIALIST = "Documentation & Operations Specialist"
    EXECUTIVE_ASSISTANT = "Executive Assistant"
    CLIENT_SERVICES_COORDINATOR = "Client Services Coordinator"
    OTHER = "Other"


class EmploymentStatusEnum(str, Enum):
    """Employment status values."""
    ACTIVE = "Active"
    ON_LEAVE = "On Leave"
    TERMINATED = "Terminated"


class ContactStatusEnum(str, Enum):
    """Client contact status values."""
    ACTIVE = "Active"
    TERMINATED = "Terminated"
    ON_LEAVE = "On Leave"


class MeetingTypeEnum(str, Enum):
    """Meeting type classifications."""
    RELATIONSHIP_REVIEW = "Relationship Review"
    CREDIT_DISCUSSION = "Credit Discussion"
    PRICING_MEETING = "Pricing Meeting"
    ONBOARDING_KYC = "Onboarding / KYC"
    PROSPECTING = "Prospecting"
    ISSUE_RESOLUTION = "Issue Resolution"
    OTHER = "Other"


class ActionItemStatusEnum(str, Enum):
    """Action item status values."""
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class ProspectStageEnum(str, Enum):
    """Prospect pipeline stages."""
    LEAD = "Lead"
    EARLY_CONVERSATION = "Early Conversation"
    DISCOVERY = "Discovery"
    PROPOSAL = "Proposal"
    NEGOTIATION = "Negotiation"
    WON = "Won"
    LOST = "Lost"


class ProductEnum(str, Enum):
    """Product offerings."""
    CASH_MANAGEMENT = "Cash Management"
    INTERNATIONAL_PAYMENTS = "International Payments"
    FX = "FX"
    DOMESTIC_PAYMENTS = "Domestic Payments"
    RECEIVABLES_MANAGEMENT = "Receivables Management"
    CAPITAL_MARKETS = "Capital Markets"
    CREDIT = "Credit"
    TRADE_FINANCE = "Trade Finance"
    TREASURY_SOLUTIONS = "Treasury Solutions"
    COMMERCIAL_CARD = "Commercial Card"


class ProspectSourceEnum(str, Enum):
    """Prospect source channels."""
    REFERRAL = "Referral"
    EVENT = "Event"
    COLD_OUTREACH = "Cold Outreach"
    INBOUND = "Inbound"
    PARTNER = "Partner"
    OTHER = "Other"


class LostAgainstEnum(str, Enum):
    """Competitor banks."""
    CHASE = "Chase"
    BANK_OF_AMERICA = "Bank of America"
    CITI = "Citi"
    WELLS_FARGO = "Wells Fargo"
    REGIONAL_BANK = "Regional Bank"
    OTHER = "Other"
    UNKNOWN = "Unknown"


class LostReasonEnum(str, Enum):
    """Reasons for lost prospects."""
    PRICING = "Pricing"
    PRODUCT_FIT = "Product Fit"
    RELATIONSHIP = "Relationship"
    SPEED = "Speed"
    RISK_APPETITE = "Risk Appetite"
    CREDIT_TERMS = "Credit Terms"
    OTHER = "Other"


# ==============================
# MODELS
# ==============================

class Account(BaseModel):
    """Client legal entity in Salesforce CRM.
    
    Used for client 360, coverage assignment, sales reporting, and linking
    meetings, contacts, and opportunities.
    """
    
    table_name: ClassVar[str] = "Accounts"
    
    account_id: str = Field(
        ...,
        description="Unique identifier for the client account in CRM."
    )
    legal_name: str = Field(
        ...,
        description="Registered legal name of the client entity."
    )
    main_segment: MainSegmentEnum = Field(
        ...,
        description="Client segment classification for coverage and reporting."
    )
    country_of_domicile: str = Field(
        ...,
        description="Country where the entity is legally registered (ISO 3166-1 alpha-2)."
    )
    registered_address_line1: Optional[str] = Field(
        None,
        description="Registered street address (line 1)."
    )
    registered_city: Optional[str] = Field(
        None,
        description="Registered city for the client's mailing address."
    )
    registered_postal_code: Optional[str] = Field(
        None,
        description="Postal or ZIP code for the client's registered address."
    )
    parent_account_id: Optional[str] = Field(
        None,
        description="Immediate parent entity within the group structure (FK to Accounts.account_id)."
    )
    primary_rm_employee_id: Optional[str] = Field(
        None,
        description="Employee responsible as primary relationship manager (FK to Employees.employee_id)."
    )
    director_employee_id: Optional[str] = Field(
        None,
        description="Director responsible for the account (FK to Employees.employee_id)."
    )
    kyc_status: Optional[KYCStatusEnum] = Field(
        None,
        description="Overall KYC status for the account."
    )
    kyc_next_review_date: Optional[str] = Field(
        None,
        description="Next planned KYC review date (ISO-8601)."
    )
    is_active: bool = Field(
        ...,
        description="Indicates whether the account is active for new business."
    )
    created_at: str = Field(
        ...,
        description="Timestamp when the account record was first created (ISO-8601)."
    )
    updated_at: str = Field(
        ...,
        description="Timestamp of the most recent update (ISO-8601, system-generated)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this account."""
        return self.account_id


class ClientContact(BaseModel):
    """Individual client representative in Salesforce.
    
    Used for meeting tracking, outreach, KYC support, coverage mapping,
    and portal access management.
    """
    
    table_name: ClassVar[str] = "ClientContacts"
    
    client_employee_id: str = Field(
        ...,
        description="Unique identifier for the client contact within CRM."
    )
    account_id: str = Field(
        ...,
        description="Client account this contact is associated with (FK to Accounts.account_id)."
    )
    first_name: str = Field(
        ...,
        description="Contact's first name."
    )
    last_name: str = Field(
        ...,
        description="Contact's last name."
    )
    email: str = Field(
        ...,
        description="Contact's business email address."
    )
    job_title: Optional[str] = Field(
        None,
        description="Contact's job title at the client organization."
    )
    relationship_owner_employee_id: Optional[str] = Field(
        None,
        description="Employee responsible for the relationship with this person (FK to Employees.employee_id)."
    )
    executive_assistant_employee_id: Optional[str] = Field(
        None,
        description="Client contact ID of the executive's EA (FK to ClientContacts.client_employee_id)."
    )
    phone_number: Optional[str] = Field(
        None,
        description="Primary business phone number of the contact."
    )
    scope: Optional[str] = Field(
        None,
        description="Role of the contact in the relationship and decision process."
    )
    is_primary_contact: Optional[bool] = Field(
        None,
        description="Indicates whether this is the primary contact for the account."
    )
    preferred_language: Optional[str] = Field(
        None,
        description="Preferred communication language (ISO 639-1 code)."
    )
    is_active: bool = Field(
        ...,
        description="Indicates if the contact is still valid/active for outreach."
    )
    status: Optional[ContactStatusEnum] = Field(
        None,
        description="Employment status of the client contact."
    )
    termination_date: Optional[str] = Field(
        None,
        description="Date when the contact's employment was terminated (ISO-8601)."
    )
    termination_reason: Optional[str] = Field(
        None,
        description="Reason for the contact's termination."
    )
    created_at: str = Field(
        ...,
        description="Timestamp when the contact record was created (ISO-8601)."
    )
    updated_at: str = Field(
        ...,
        description="Timestamp of the most recent update (ISO-8601, system-generated)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this contact."""
        return self.client_employee_id


class Employee(BaseModel):
    """Bank employee in Salesforce CRM.
    
    Sourced from HR but replicated into Salesforce for ownership,
    routing, and reporting.
    """
    
    table_name: ClassVar[str] = "Employees"
    
    employee_id: str = Field(
        ...,
        description="Unique employee identifier."
    )
    email: str = Field(
        ...,
        description="Employee work email address."
    )
    first_name: str = Field(
        ...,
        description="Employee first name."
    )
    last_name: str = Field(
        ...,
        description="Employee last name."
    )
    job_title: Optional[JobTitleEnum] = Field(
        None,
        description="Employee job title."
    )
    department: Optional[str] = Field(
        None,
        description="Identifier for the employee's department or business unit."
    )
    supervisor_employee_id: Optional[str] = Field(
        None,
        description="Direct manager's employee_id (FK to Employees.employee_id)."
    )
    office_location: Optional[str] = Field(
        None,
        description="Primary office location or branch for the employee."
    )
    employment_status: EmploymentStatusEnum = Field(
        ...,
        description="Current employment status from HR."
    )
    created_at: str = Field(
        ...,
        description="Timestamp when employee record was synchronized into CRM (ISO-8601)."
    )
    updated_at: str = Field(
        ...,
        description="Timestamp of the most recent update (ISO-8601, system-generated)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this employee."""
        return self.employee_id


class ClientMeeting(BaseModel):
    """RM-to-client meeting record in Salesforce.
    
    Used for relationship management, sales analytics, credit coordination,
    KYC triggers, and regulatory documentation.
    """
    
    table_name: ClassVar[str] = "ClientMeetings"
    
    meeting_id: str = Field(
        ...,
        description="Unique identifier for the meeting (Salesforce Event ID)."
    )
    subject: str = Field(
        ...,
        description="Short title describing the meeting purpose."
    )
    meeting_date: str = Field(
        ...,
        description="Meeting date (ISO-8601)."
    )
    account_id: str = Field(
        ...,
        description="Client account associated with the meeting (FK to Accounts.account_id)."
    )
    owner_employee_id: str = Field(
        ...,
        description="RM or coverage banker who owns the meeting record (FK to Employees.employee_id)."
    )
    client_employee_id: Optional[str] = Field(
        None,
        description="Primary client contact who attended (FK to ClientContacts.client_employee_id)."
    )
    internal_attendees: Optional[str] = Field(
        None,
        description="List of internal stakeholders attending (IDs or names)."
    )
    client_attendees: Optional[str] = Field(
        None,
        description="List of client attendees (IDs or names)."
    )
    meeting_type: MeetingTypeEnum = Field(
        ...,
        description="Classification of the meeting."
    )
    products_discussed: Optional[str] = Field(
        None,
        description="Products or services covered in the meeting (multi-select)."
    )
    summary_notes: Optional[str] = Field(
        None,
        description="Key discussion points and qualitative notes."
    )
    next_steps: Optional[str] = Field(
        None,
        description="Next steps for the meeting with deadlines and responsible."
    )
    actions_required: Optional[str] = Field(
        None,
        description="Actions required from the meeting (Yes/No)."
    )
    updated_at: str = Field(
        ...,
        description="Timestamp of the most recent update (ISO-8601, system-generated)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this meeting."""
        return self.meeting_id


class ActionItem(BaseModel):
    """Action item and follow-up task in Salesforce.
    
    Generated from client meetings or standalone tasks. Used for task management,
    accountability tracking, and meeting follow-up workflows.
    """
    
    table_name: ClassVar[str] = "ActionItems"
    
    action_item_id: str = Field(
        ...,
        description="Unique identifier for the action item."
    )
    meeting_id: Optional[str] = Field(
        None,
        description="Meeting this action originated from (FK to ClientMeetings.meeting_id)."
    )
    account_id: str = Field(
        ...,
        description="Client account this action relates to (FK to Accounts.account_id)."
    )
    description: str = Field(
        ...,
        description="Description of the action item or task."
    )
    assigned_to_employee_id: str = Field(
        ...,
        description="Employee responsible for completing the action (FK to Employees.employee_id)."
    )
    due_date: str = Field(
        ...,
        description="Target completion date (ISO-8601)."
    )
    status: ActionItemStatusEnum = Field(
        ...,
        description="Current status of the action item."
    )
    created_by_employee_id: str = Field(
        ...,
        description="Employee who created the action item (FK to Employees.employee_id)."
    )
    created_at: str = Field(
        ...,
        description="Timestamp when action item was created (ISO-8601)."
    )
    completed_at: Optional[str] = Field(
        None,
        description="Timestamp when action item was marked complete (ISO-8601)."
    )
    reminder_enabled: Optional[bool] = Field(
        None,
        description="True if reminder notification is enabled."
    )
    reminder_days_before: Optional[int] = Field(
        None,
        description="Number of days before due_date to send reminder."
    )
    reminder_time: Optional[str] = Field(
        None,
        description="Time of day to send reminder (e.g., '09:00')."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this action item."""
        return self.action_item_id


class Prospect(BaseModel):
    """Prospective client entry in early sales pipeline.
    
    Used for tracking potential new clients before formal onboarding.
    Field names align with Accounts table for easy conversion when won.
    """
    
    table_name: ClassVar[str] = "Prospects"
    
    prospect_id: str = Field(
        ...,
        description="Unique identifier for the prospect entry."
    )
    legal_name: str = Field(
        ...,
        description="Prospective client company name."
    )
    prospective_revenue_MUSD: Optional[str] = Field(
        None,
        description="Estimated annual revenue in millions USD (approximate)."
    )
    main_segment: Optional[MainSegmentEnum] = Field(
        None,
        description="Client segment classification."
    )
    country_of_domicile: Optional[str] = Field(
        None,
        description="Country where the entity is legally registered (ISO 3166-1 alpha-2)."
    )
    stage: ProspectStageEnum = Field(
        ...,
        description="Current pipeline stage."
    )
    probability: Optional[int] = Field(
        None,
        description="Win probability percentage (0-100)."
    )
    products_in_scope: Optional[str] = Field(
        None,
        description="Products being discussed with the prospect (multi-select)."
    )
    primary_rm_employee_id: Optional[str] = Field(
        None,
        description="Employee responsible as primary relationship manager (FK to Employees.employee_id)."
    )
    director_employee_id: Optional[str] = Field(
        None,
        description="Director overseeing this prospect (FK to Employees.employee_id)."
    )
    source: Optional[ProspectSourceEnum] = Field(
        None,
        description="How the prospect was identified."
    )
    lost_date: Optional[str] = Field(
        None,
        description="Date when prospect was marked as Lost (ISO-8601)."
    )
    lost_against: Optional[LostAgainstEnum] = Field(
        None,
        description="Competitor(s) who won the deal."
    )
    lost_reason: Optional[LostReasonEnum] = Field(
        None,
        description="Primary reason for loss."
    )
    notes: Optional[str] = Field(
        None,
        description="Free-text notes about the prospect and conversations."
    )
    created_by_employee_id: str = Field(
        ...,
        description="Employee who created this prospect entry (FK to Employees.employee_id)."
    )
    created_at: str = Field(
        ...,
        description="Timestamp when prospect was created (ISO-8601)."
    )
    updated_at: Optional[str] = Field(
        None,
        description="Timestamp of last update (ISO-8601)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this prospect."""
        return self.prospect_id


__all__ = [
    # Enums
    "MainSegmentEnum",
    "KYCStatusEnum",
    "JobTitleEnum",
    "EmploymentStatusEnum",
    "ContactStatusEnum",
    "MeetingTypeEnum",
    "ActionItemStatusEnum",
    "ProspectStageEnum",
    "ProductEnum",
    "ProspectSourceEnum",
    "LostAgainstEnum",
    "LostReasonEnum",
    # Models
    "Account",
    "ClientContact",
    "Employee",
    "ClientMeeting",
    "ActionItem",
    "Prospect",
]
