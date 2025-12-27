"""ServiceNow specific Pydantic models."""

import enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class TableName(str, enum.Enum):
    """Enum of valid table names in ServiceNow."""

    INCIDENT = "incident"
    CASE = "sn_customerservice_case"
    SYS_USER = "sys_user"
    CORE_COMPANY = "core_company"
    SYS_USER_GROUP = "sys_user_group"
    KB_KNOWLEDGE = "kb_knowledge"
    LABEL = "label"
    LABEL_ENTRY = "label_entry"


class IncidentStateEnum(int, enum.Enum):
    """Enum of valid incident state values."""

    NEW = 1
    IN_PROGRESS = 2
    ON_HOLD = 3
    RESOLVED = 6
    CLOSED = 7
    CANCELED = 8


class CaseStateEnum(int, enum.Enum):
    """Enum of valid case state values."""

    NEW = 1
    OPEN = 10
    AWAITING_INFO = 18
    RESOLVED = 6
    CLOSED = 3


class ImpactEnum(int, enum.Enum):
    """Enum of valid impact values."""

    HIGH = 1
    MEDIUM = 2
    LOW = 3


class UrgencyEnum(int, enum.Enum):
    """Enum of valid urgency values."""

    HIGH = 1
    MEDIUM = 2
    LOW = 3


class PriorityEnum(int, enum.Enum):
    """Enum of valid priority values."""

    CRITICAL = 1
    HIGH = 2
    MODERATE = 3
    LOW = 4


class IncidentCategoryEnum(str, enum.Enum):
    """Enum of valid incident category values."""

    HARDWARE = "hardware"
    SOFTWARE = "software"
    NETWORK = "network"
    ACCESS = "access"
    REQUEST = "request"
    INQUIRY = "inquiry"


class CloseCodeEnum(str, enum.Enum):
    """Enum of valid close code values."""

    SOLVED_PERMANENTLY = "Solved (Permanently)"
    SOLVED_WORKAROUND = "Solved (Workaround)"
    NOT_SOLVED = "Not Solved"
    CANCELED = "Canceled"
    DUPLICATE = "Duplicate"


class CaseTypeEnum(str, enum.Enum):
    """Enum of valid case type values."""

    QUESTION = "question"
    ISSUE = "issue"
    REQUEST = "request"
    COMPLAINT = "complaint"


class CaseCategoryEnum(str, enum.Enum):
    """Enum of valid case category values."""

    BILLING = "billing"
    TECHNICAL = "technical"
    SHIPPING = "shipping"
    ACCOUNT = "account"


class UserRoleTypeEnum(str, enum.Enum):
    """Enum of valid user role type values."""

    EMPLOYEE = "employee"
    CUSTOMER = "customer"
    AGENT = "agent"
    VIP_CUSTOMER = "vip_customer"


class WorkflowStateEnum(str, enum.Enum):
    """Enum of valid KB article workflow state values."""

    DRAFT = "draft"
    REVIEW = "review"
    PUBLISHED = "published"
    RETIRED = "retired"


class LabelViewableByEnum(str, enum.Enum):
    """Enum of valid label viewable_by values."""

    ME = "me"
    GROUP = "group"
    EVERYONE = "everyone"


# === JOURNAL ENTRY MODEL ===

class JournalEntry(BaseModel):
    """Model for comments and work notes entries."""

    author_sys_id: str = Field(..., description="sys_id of the user who created the entry")
    created_at: str = Field(..., description="Creation timestamp (ISO8601)")
    text: str = Field(..., description="Entry text content")


# === ENTITY MODELS ===

class Incident(BaseModel):
    """Incident entity model."""

    model_config = ConfigDict(extra="allow")  # Allow custom u_* fields

    sys_id: str = Field(..., description="Unique system identifier (32-char hex).")
    number: str = Field(..., description="Human-readable ticket number (format: INC0000001).")
    short_description: str = Field(..., description="Brief summary of the incident.")
    description: Optional[str] = Field(None, description="Detailed description of the issue.")
    caller_id: str = Field(..., description="Reference to sys_user who reported the incident.")
    opened_by: str = Field(..., description="Reference to sys_user who opened the record.")
    opened_at: str = Field(..., description="Creation timestamp (ISO8601).")
    assignment_group: Optional[str] = Field(None, description="Reference to sys_user_group.")
    assigned_to: Optional[str] = Field(None, description="Reference to sys_user assigned to work the incident.")
    state: int = Field(..., description="Current workflow state.")
    impact: int = Field(..., description="Business impact assessment (1-3).")
    urgency: int = Field(..., description="Time sensitivity assessment (1-3).")
    priority: int = Field(..., description="Work priority (1-4, auto-calculated).")
    category: Optional[str] = Field(None, description="Incident classification category.")
    subcategory: Optional[str] = Field(None, description="Sub-classification within category.")
    close_notes: Optional[str] = Field(None, description="Resolution notes.")
    close_code: Optional[str] = Field(None, description="Resolution classification code.")
    resolved_at: Optional[str] = Field(None, description="Timestamp when resolved (ISO8601).")
    resolved_by: Optional[str] = Field(None, description="Reference to sys_user who resolved.")
    closed_at: Optional[str] = Field(None, description="Timestamp when closed (ISO8601).")
    comments: Optional[List[JournalEntry]] = Field(None, description="Array of public comment entries.")
    work_notes: Optional[List[JournalEntry]] = Field(None, description="Array of internal work note entries.")

    def get_id(self) -> str:
        """Return the ID of this incident."""
        return self.sys_id


class Case(BaseModel):
    """Customer service case entity model."""

    model_config = ConfigDict(extra="allow")  # Allow custom u_* fields

    sys_id: str = Field(..., description="Unique system identifier (32-char hex).")
    number: str = Field(..., description="Human-readable case number (format: CS0000001).")
    short_description: str = Field(..., description="Brief summary of the case.")
    description: Optional[str] = Field(None, description="Detailed description of the customer issue.")
    contact: str = Field(..., description="Reference to sys_user representing the customer contact.")
    account: Optional[str] = Field(None, description="Reference to core_company (customer's company).")
    opened_by: str = Field(..., description="Reference to sys_user who opened the record.")
    opened_at: str = Field(..., description="Creation timestamp (ISO8601).")
    assignment_group: Optional[str] = Field(None, description="Reference to sys_user_group.")
    assigned_to: Optional[str] = Field(None, description="Reference to sys_user assigned to work the case.")
    state: int = Field(..., description="Current workflow state.")
    priority: int = Field(..., description="Work priority (1-4).")
    impact: Optional[int] = Field(None, description="Optional business impact assessment (1-3).")
    urgency: Optional[int] = Field(None, description="Optional time sensitivity assessment (1-3).")
    type: Optional[str] = Field(None, description="Case type classification.")
    category: Optional[str] = Field(None, description="Case category.")
    close_notes: Optional[str] = Field(None, description="Resolution notes.")
    close_code: Optional[str] = Field(None, description="Resolution classification code.")
    resolved_at: Optional[str] = Field(None, description="Timestamp when resolved (ISO8601).")
    closed_at: Optional[str] = Field(None, description="Timestamp when closed (ISO8601).")
    comments: Optional[List[JournalEntry]] = Field(None, description="Array of public comment entries.")
    work_notes: Optional[List[JournalEntry]] = Field(None, description="Array of internal work note entries.")

    def get_id(self) -> str:
        """Return the ID of this case."""
        return self.sys_id


class SysUser(BaseModel):
    """User entity model."""

    model_config = ConfigDict(extra="allow")  # Allow custom u_* fields

    sys_id: str = Field(..., description="Unique system identifier.")
    user_name: str = Field(..., description="Login username (unique).")
    email: str = Field(..., description="Email address (unique).")
    first_name: str = Field(..., description="First name.")
    last_name: str = Field(..., description="Last name.")
    name: str = Field(..., description="Full display name.")
    company: Optional[str] = Field(None, description="Reference to core_company.")
    phone: Optional[str] = Field(None, description="Primary phone number.")
    active: bool = Field(..., description="Whether the user account is active.")
    u_role_type: Optional[str] = Field(None, description="Optional role classification.")

    def get_id(self) -> str:
        """Return the ID of this user."""
        return self.sys_id


class CoreCompany(BaseModel):
    """Company entity model."""

    model_config = ConfigDict(extra="allow")  # Allow custom u_* fields

    sys_id: str = Field(..., description="Unique system identifier.")
    name: str = Field(..., description="Company name.")
    account_number: Optional[str] = Field(None, description="Optional account number.")
    u_external: Optional[bool] = Field(None, description="Flag to distinguish internal vs external customer companies.")

    def get_id(self) -> str:
        """Return the ID of this company."""
        return self.sys_id


class SysUserGroup(BaseModel):
    """User group entity model."""

    model_config = ConfigDict(extra="forbid")

    sys_id: str = Field(..., description="Unique system identifier.")
    name: str = Field(..., description="Group name.")
    description: Optional[str] = Field(None, description="Optional group description.")

    def get_id(self) -> str:
        """Return the ID of this group."""
        return self.sys_id


class KbKnowledge(BaseModel):
    """Knowledge base article entity model."""

    model_config = ConfigDict(extra="forbid")

    sys_id: str = Field(..., description="Unique system identifier.")
    number: str = Field(..., description="Article number (e.g., KB0012345).")
    short_description: str = Field(..., description="Article title/summary.")
    text: str = Field(..., description="Full article body (HTML or plain text).")
    knowledge_base: Optional[str] = Field(None, description="Reference to parent knowledge base.")
    kb_category: Optional[str] = Field(None, description="Category path (e.g., 'network/vpn').")
    workflow_state: str = Field(..., description="Publishing workflow state.")
    valid_to: Optional[str] = Field(None, description="Optional expiration date (ISO8601).")

    def get_id(self) -> str:
        """Return the ID of this article."""
        return self.sys_id


class Label(BaseModel):
    """Label/tag entity model."""

    model_config = ConfigDict(extra="forbid")

    sys_id: str = Field(..., description="Unique system identifier.")
    name: str = Field(..., description="Tag name (unique).")
    viewable_by: Optional[str] = Field(None, description="Visibility scope for the tag.")

    def get_id(self) -> str:
        """Return the ID of this label."""
        return self.sys_id


class LabelEntry(BaseModel):
    """Label entry (tag-to-record link) entity model."""

    model_config = ConfigDict(extra="forbid")

    sys_id: str = Field(..., description="Unique system identifier.")
    label: str = Field(..., description="Reference to label record.")
    table: str = Field(..., description="Table name of the tagged record.")
    table_key: str = Field(..., description="sys_id of the target record.")

    def get_id(self) -> str:
        """Return the ID of this label entry."""
        return self.sys_id


class TableList(BaseModel):
    """List of available tables in ServiceNow connector."""

    tables: List[str] = Field(description="Array of table names.")


class Item(BaseModel):
    """Generic item record returned from a ServiceNow table."""

    model_config = ConfigDict(extra="allow")


# === CREATE INPUT MODELS ===

class IncidentCreateInput(BaseModel):
    """Input schema for creating an incident."""

    model_config = ConfigDict(extra="allow")  # Allow custom u_* fields

    caller_id: str = Field(..., description="sys_id of sys_user (the requester).", examples=["a8f98bb0eb32010045e1a5115206fecb"])
    short_description: str = Field(..., description="Brief summary of the incident.", examples=["VPN connection failure"])
    description: Optional[str] = Field(None, description="Detailed description.", examples=["Cannot connect to VPN from home office"])
    impact: Optional[int] = Field(None, description="Business impact (1-3). Default: 3.", examples=[2])
    urgency: Optional[int] = Field(None, description="Time sensitivity (1-3). Default: 3.", examples=[2])
    category: Optional[str] = Field(None, description="Classification category.", examples=["network"])
    subcategory: Optional[str] = Field(None, description="Sub-classification.", examples=["vpn"])
    assignment_group: Optional[str] = Field(None, description="sys_id of sys_user_group.", examples=["287ebd7da9fe198100f92cc8d1d2154e"])
    assigned_to: Optional[str] = Field(None, description="sys_id of sys_user.", examples=["681ccaf9c0a8016400b98a06818d57c7"])


class CaseCreateInput(BaseModel):
    """Input schema for creating a case."""

    model_config = ConfigDict(extra="allow")  # Allow custom u_* fields

    contact: str = Field(..., description="sys_id of sys_user (customer contact).", examples=["a8f98bb0eb32010045e1a5115206fecb"])
    short_description: str = Field(..., description="Brief summary of the case.", examples=["Billing discrepancy"])
    description: Optional[str] = Field(None, description="Detailed description.", examples=["Customer was charged twice"])
    account: Optional[str] = Field(None, description="sys_id of core_company.", examples=["81ffd7d70a0a0b6400a0c1e8272dcb80"])
    priority: Optional[int] = Field(None, description="Priority (1-4).", examples=[2])
    impact: Optional[int] = Field(None, description="Impact (1-3).", examples=[2])
    urgency: Optional[int] = Field(None, description="Urgency (1-3).", examples=[2])
    type: Optional[str] = Field(None, description="Case type.", examples=["complaint"])
    category: Optional[str] = Field(None, description="Category.", examples=["billing"])
    assignment_group: Optional[str] = Field(None, description="sys_id of sys_user_group.", examples=["287ebd7da9fe198100f92cc8d1d2154e"])
    assigned_to: Optional[str] = Field(None, description="sys_id of sys_user.", examples=["681ccaf9c0a8016400b98a06818d57c7"])


class SysUserCreateInput(BaseModel):
    """Input schema for creating a sys_user."""

    model_config = ConfigDict(extra="allow")

    user_name: str = Field(..., description="Login username.", examples=["john.doe"])
    email: str = Field(..., description="Email address.", examples=["john.doe@example.com"])
    first_name: str = Field(..., description="First name.", examples=["John"])
    last_name: str = Field(..., description="Last name.", examples=["Doe"])
    name: str = Field(..., description="Full display name.", examples=["John Doe"])
    company: Optional[str] = Field(None, description="sys_id of core_company.", examples=["81ffd7d70a0a0b6400a0c1e8272dcb80"])
    phone: Optional[str] = Field(None, description="Phone number.", examples=["+1-555-0100"])
    active: bool = Field(True, description="Whether user is active.", examples=[True])
    u_role_type: Optional[str] = Field(None, description="Role classification.", examples=["employee"])


# === UPDATE INPUT MODELS ===

class IncidentUpdateInput(BaseModel):
    """Input schema for updating an incident."""

    model_config = ConfigDict(extra="allow")

    short_description: Optional[str] = Field(None, description="Brief summary.", examples=["VPN connection failure"])
    description: Optional[str] = Field(None, description="Detailed description.", examples=["Issue resolved"])
    state: Optional[int] = Field(None, description="Workflow state.", examples=[6])
    impact: Optional[int] = Field(None, description="Impact (1-3).", examples=[2])
    urgency: Optional[int] = Field(None, description="Urgency (1-3).", examples=[2])
    priority: Optional[int] = Field(None, description="Priority (1-4).", examples=[3])
    category: Optional[str] = Field(None, description="Category.", examples=["network"])
    subcategory: Optional[str] = Field(None, description="Subcategory.", examples=["vpn"])
    assignment_group: Optional[str] = Field(None, description="sys_id of sys_user_group.", examples=["287ebd7da9fe198100f92cc8d1d2154e"])
    assigned_to: Optional[str] = Field(None, description="sys_id of sys_user.", examples=["681ccaf9c0a8016400b98a06818d57c7"])
    close_notes: Optional[str] = Field(None, description="Resolution notes.", examples=["VPN credentials reset"])
    close_code: Optional[str] = Field(None, description="Resolution code.", examples=["Solved (Permanently)"])


class CaseUpdateInput(BaseModel):
    """Input schema for updating a case."""

    model_config = ConfigDict(extra="allow")

    short_description: Optional[str] = Field(None, description="Brief summary.", examples=["Billing issue resolved"])
    description: Optional[str] = Field(None, description="Detailed description.", examples=["Refund processed"])
    state: Optional[int] = Field(None, description="Workflow state.", examples=[6])
    priority: Optional[int] = Field(None, description="Priority (1-4).", examples=[3])
    impact: Optional[int] = Field(None, description="Impact (1-3).", examples=[2])
    urgency: Optional[int] = Field(None, description="Urgency (1-3).", examples=[2])
    type: Optional[str] = Field(None, description="Case type.", examples=["issue"])
    category: Optional[str] = Field(None, description="Category.", examples=["billing"])
    assignment_group: Optional[str] = Field(None, description="sys_id of sys_user_group.", examples=["287ebd7da9fe198100f92cc8d1d2154e"])
    assigned_to: Optional[str] = Field(None, description="sys_id of sys_user.", examples=["681ccaf9c0a8016400b98a06818d57c7"])
    close_notes: Optional[str] = Field(None, description="Resolution notes.", examples=["Refund applied"])
    close_code: Optional[str] = Field(None, description="Resolution code.", examples=["Solved (Permanently)"])


class TicketSearchCriteria(BaseModel):
    """Search criteria for filtering tickets."""

    model_config = ConfigDict(extra="forbid")

    caller_id: Optional[str] = Field(None, description="Filter by caller_id sys_id (incident only).", examples=["a8f98bb0eb32010045e1a5115206fecb"])
    contact: Optional[str] = Field(None, description="Filter by contact sys_id (case only).", examples=["a8f98bb0eb32010045e1a5115206fecb"])
    account: Optional[str] = Field(None, description="Filter by account sys_id (case only).", examples=["81ffd7d70a0a0b6400a0c1e8272dcb80"])
    state: Optional[List[int]] = Field(None, description="Filter by allowed states.", examples=[[1, 2, 6]])
    exclude_state: Optional[List[int]] = Field(None, description="Exclude specific states.", examples=[[7, 8]])
    assignment_group: Optional[str] = Field(None, description="Filter by assignment_group sys_id.", examples=["287ebd7da9fe198100f92cc8d1d2154e"])
    assigned_to: Optional[str] = Field(None, description="Filter by assigned_to sys_id.", examples=["681ccaf9c0a8016400b98a06818d57c7"])
    opened_at_from: Optional[str] = Field(None, description="Filter by opened_at >= value (ISO8601).", examples=["2025-01-01T00:00:00Z"])
    opened_at_to: Optional[str] = Field(None, description="Filter by opened_at <= value (ISO8601).", examples=["2025-12-31T23:59:59Z"])
    limit: Optional[int] = Field(20, description="Maximum number of results. Default: 20.", examples=[20])


class KbSearchResult(BaseModel):
    """Simplified KB article result for search."""

    model_config = ConfigDict(extra="forbid")

    sys_id: str = Field(..., description="Article sys_id.")
    number: str = Field(..., description="Article number.")
    short_description: str = Field(..., description="Article title.")
    snippet: str = Field(..., description="Relevant text excerpt.")
    knowledge_base: Optional[str] = Field(None, description="Knowledge base reference.")
    kb_category: Optional[str] = Field(None, description="Category path.")


class TicketIdentifier(BaseModel):
    """Ticket identifier model."""

    model_config = ConfigDict(extra="forbid")

    number: Optional[str] = Field(None, description="Ticket number (e.g., INC0001001).", examples=["INC0001001"])
    sys_id: Optional[str] = Field(None, description="Ticket sys_id.", examples=["46f09e8a2ff72110dcbcf13c2799b694"])


class JournalInput(BaseModel):
    """Journal entry input model."""

    model_config = ConfigDict(extra="forbid")

    comment: Optional[str] = Field(None, description="Public customer-visible comment.", examples=["Please try connecting again"])
    work_note: Optional[str] = Field(None, description="Internal work note.", examples=["Reset credentials in AD"])
