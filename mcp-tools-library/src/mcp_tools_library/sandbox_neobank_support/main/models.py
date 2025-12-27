
"""Data models for Sandbox Banking MCP server."""

from enum import Enum
from typing import List, Optional, ClassVar
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


# ==================== Enums ====================

class ApprovalRequestType(str, Enum):
    """Types of approval requests"""
    ACCESS_REQUEST = "access_request"
    HARDWARE_PURCHASE = "hardware_purchase"
    DATA_EXPORT = "data_export"
    EXCEPTION_REQUEST = "exception_request"
    POLICY_OVERRIDE = "policy_override"


class ApprovalRequestStatus(str, Enum):
    """Status of approval requests"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class ApprovalUrgency(str, Enum):
    """Urgency levels for approval requests"""
    STANDARD = "standard"
    URGENT = "urgent"
    CRITICAL = "critical"


class AvailabilityStatus(str, Enum):
    """Employee availability status"""
    AVAILABLE = "available"
    ON_LEAVE = "on_leave"
    UNAVAILABLE = "unavailable"


class GenericAccessLevel(str, Enum):
    """Generic access levels used across multiple systems"""
    READ_ONLY = "read_only"
    READ_WRITE = "read_write"
    ADMIN = "admin"


class ActimizeAccessLevel(str, Enum):
    """Access levels for Actimize AML platform"""
    ANALYST = "analyst"
    INVESTIGATOR = "investigator"
    ADMIN = "admin"


class QuantivateRole(str, Enum):
    """Roles in Quantivate compliance system"""
    VIEWER = "viewer"
    CASE_MANAGER = "case_manager"
    COMPLIANCE_OFFICER = "compliance_officer"
    ADMIN = "admin"


class ComplianceCaseType(str, Enum):
    """Types of compliance cases"""
    AML_INVESTIGATION = "aml_investigation"
    FRAUD_INVESTIGATION = "fraud_investigation"
    REGULATORY_AUDIT = "regulatory_audit"
    INTERNAL_AUDIT = "internal_audit"
    CUSTOMER_COMPLAINT = "customer_complaint"


class ComplianceCaseStatus(str, Enum):
    """Status of compliance cases"""
    OPEN = "open"
    UNDER_INVESTIGATION = "under_investigation"
    PENDING_REVIEW = "pending_review"
    CLOSED = "closed"
    ESCALATED = "escalated"


class SnowflakeWarehouseRole(str, Enum):
    """Roles in Snowflake data warehouse"""
    READ_ONLY = "read_only"
    ANALYST = "analyst"
    DATA_ENGINEER = "data_engineer"
    ADMIN = "admin"


class BIPlatform(str, Enum):
    """BI platform types"""
    TABLEAU = "tableau"
    POWERBI = "powerbi"
    LOOKER = "looker"


class BIPermissionLevel(str, Enum):
    """Permission levels for BI dashboards"""
    VIEWER = "viewer"
    EDITOR = "editor"
    ADMIN = "admin"


class DataSensitivity(str, Enum):
    """Data sensitivity classifications"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    CUSTOMER_PII = "customer_pii"
    FINANCIAL_DATA = "financial_data"
    COMPLIANCE_RESTRICTED = "compliance_restricted"


class GitHubAccessLevel(str, Enum):
    """Access levels for GitHub repositories"""
    READ = "read"
    WRITE = "write"
    ADMIN = "admin"


class ProcurementOrderStatus(str, Enum):
    """Status of hardware procurement orders"""
    PENDING = "pending"
    APPROVED = "approved"
    ORDERED = "ordered"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class NotificationType(str, Enum):
    """Types of email notifications"""
    ACCESS_PROVISIONING_CONFIRMATION = "access_provisioning_confirmation"
    POST_FACTO_MANAGER_ALERT = "post_facto_manager_alert"
    BREAKING_GLASS_ALERT = "breaking_glass_alert"
    HARDWARE_ASSIGNMENT_CONFIRMATION = "hardware_assignment_confirmation"
    ESCALATION_NOTICE = "escalation_notice"
    APPROVAL_REQUEST = "approval_request"
    GENERAL_NOTIFICATION = "general_notification"


class EmailPriority(str, Enum):
    """Email priority levels"""
    NORMAL = "normal"
    URGENT = "urgent"
    CRITICAL = "critical"


class EmploymentStatus(str, Enum):
    """Employment status"""
    ACTIVE = "active"
    ON_LEAVE = "on_leave"
    DEPARTING = "departing"
    TERMINATED = "terminated"


class Department(str, Enum):
    """Department names"""
    EXECUTIVE_LEADERSHIP = "executive_leadership"
    PRODUCT_ENGINEERING = "product_engineering"
    CUSTOMER_SUPPORT = "customer_support"
    SALES = "sales"
    MARKETING = "marketing"
    FINANCE_ACCOUNTING = "finance_accounting"
    HR = "hr"
    LEGAL = "legal"
    COMPLIANCE_RISK = "compliance_risk"
    IT_SECURITY = "it_security"
    IT_OPERATIONS = "it_operations"


class Office(str, Enum):
    """Office locations"""
    SF = "sf"
    NYC = "nyc"
    AUSTIN = "austin"
    REMOTE = "remote"


class OfficeLocation(str, Enum):
    """Office location values."""
    SF = "sf"
    NYC = "nyc"
    AUSTIN = "austin"
    REMOTE = "remote"


class AWSEnvironment(str, Enum):
    """AWS environment values."""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class AWSAccessLevel(str, Enum):
    """AWS access level values."""
    READ_ONLY = "read_only"
    POWER_USER = "power_user"
    ADMIN = "admin"


class VPNProfile(str, Enum):
    """VPN profile values."""
    STANDARD_EMPLOYEE = "standard_employee"
    ENGINEER_DEV = "engineer_dev"
    ENGINEER_PROD = "engineer_prod"
    COMPLIANCE = "compliance"
    FINANCE = "finance"


class LicenseType(str, Enum):
    """License type values."""
    STANDARD = "standard"
    ENTERPRISE = "enterprise"
    INDIVIDUAL = "individual"
    UNLIMITED = "unlimited"


class DeviceType(str, Enum):
    """Device type values."""
    LAPTOP_STANDARD = "laptop_standard"
    LAPTOP_PREMIUM = "laptop_premium"
    MONITOR = "monitor"
    DOCKING_STATION = "docking_station"
    HEADSET = "headset"
    KEYBOARD = "keyboard"
    MOUSE = "mouse"


class WarehouseLocation(str, Enum):
    """Warehouse location values."""
    SF = "sf"
    NYC = "nyc"
    AUSTIN = "austin"
    REMOTE_SHIP = "remote_ship"


class DeviceCondition(str, Enum):
    """Device condition values."""
    NEW = "new"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    RETIRED = "retired"


class BIAccessGroup(str, Enum):
    """BI access group values."""
    BI_MARKETING_VIEWERS = "bi_marketing_viewers"
    BI_FINANCE_VIEWERS = "bi_finance_viewers"
    BI_EXECUTIVE = "bi_executive"
    BI_PRODUCT_ANALYTICS = "bi_product_analytics"
    BI_OPERATIONS = "bi_operations"
    BI_COMPLIANCE = "bi_compliance"


class EmailDeliveryStatus(str, Enum):
    """Email delivery status values."""
    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    BOUNCED = "bounced"


# ==================== Models ====================

class Employee(BaseModel):
    """Employee model from Workday HRIS."""
    
    id: str = Field(..., description="Unique identifier (format: WD-######)")
    email: str = Field(..., description="Corporate email address")
    full_name: str = Field(..., description="Employee's full name")
    level: int = Field(..., description="Employee level (1-8+)")
    department: Department = Field(..., description="Department enum value")
    role: str = Field(..., description="Job title/role")
    office_location: OfficeLocation = Field(..., description="Office location or remote")
    start_date: str = Field(..., description="Employment start date in ISO 8601 format")
    manager_id: Optional[str] = Field(None, description="Manager's Workday ID")
    employment_status: EmploymentStatus = Field(default=EmploymentStatus.ACTIVE, description="Current employment status")
    is_contractor: bool = Field(default=False, description="Whether employee is a contractor")
    
    def get_id(self) -> str:
        """Return the unique identifier for this employee."""
        return self.id


class OktaAppAccess(BaseModel):
    """Okta application access record."""
    
    id: str = Field(..., description="Unique identifier (format: OAA-########)")
    employee_id: str = Field(..., description="Employee ID reference")
    app_name: str = Field(..., description="Application name")
    access_level: GenericAccessLevel = Field(..., description="Access level")
    granted_at: str = Field(..., description="Timestamp when granted in ISO 8601 format")
    granted_by: str = Field(..., description="Who granted the access")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[str] = Field(None, description="Timestamp when revoked in ISO 8601 format")
    
    def get_id(self) -> str:
        """Return the unique identifier for this access record."""
        return self.id


class OktaGroupMembership(BaseModel):
    """Okta group membership record."""
    
    id: str = Field(..., description="Unique identifier (format: OGM-########)")
    employee_id: str = Field(..., description="Employee ID reference")
    group_name: str = Field(..., description="Group name")
    added_at: str = Field(..., description="Timestamp when added in ISO 8601 format")
    added_by: str = Field(..., description="Who added to group")
    is_active: bool = Field(default=True, description="Whether membership is active")
    
    def get_id(self) -> str:
        """Return the unique identifier for this membership."""
        return self.id


class AWSAccess(BaseModel):
    """AWS console access record."""
    
    id: str = Field(..., description="Unique identifier (format: AWS-########)")
    employee_id: str = Field(..., description="Employee ID reference")
    environment: AWSEnvironment = Field(..., description="AWS environment")
    access_level: AWSAccessLevel = Field(..., description="Access level")
    granted_at: str = Field(..., description="Timestamp when granted in ISO 8601 format")
    granted_by: str = Field(..., description="Who granted the access")
    is_temporary: bool = Field(default=False, description="Whether access is temporary")
    expires_at: Optional[str] = Field(None, description="Expiration timestamp in ISO 8601 format")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[str] = Field(None, description="Timestamp when revoked in ISO 8601 format")
    
    def get_id(self) -> str:
        """Return the unique identifier for this access record."""
        return self.id


class VPNAccess(BaseModel):
    """VPN profile access record."""
    
    table_name: ClassVar[str] = "vpnaccess"
    
    id: str = Field(..., description="Unique identifier (format: VPN-########)")
    employee_id: str = Field(..., description="Employee ID reference")
    vpn_profile: VPNProfile = Field(..., description="VPN profile")
    granted_at: str = Field(..., description="Timestamp when granted in ISO 8601 format")
    granted_by: str = Field(..., description="Who granted the access")
    is_temporary: bool = Field(default=False, description="Whether access is temporary")
    expires_at: Optional[str] = Field(None, description="Expiration timestamp in ISO 8601 format")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[str] = Field(None, description="Timestamp when revoked in ISO 8601 format")
    
    def get_id(self) -> str:
        """Return the unique identifier for this access record."""
        return self.id


class SoftwareLicense(BaseModel):
    """Software license pool inventory."""
    
    id: str = Field(..., description="Unique identifier (format: LIC-########)")
    software_name: str = Field(..., description="Software product name")
    license_type: LicenseType = Field(..., description="Type of license pool")
    total_licenses: Optional[int] = Field(None, description="Total licenses in pool (null for unlimited)")
    annual_cost_per_license: Optional[int] = Field(None, description="Annual cost per license in USD")
    
    def get_id(self) -> str:
        """Return the unique identifier for this license."""
        return self.id


class LicenseAllocation(BaseModel):
    """Individual license allocation to employee."""
    
    id: str = Field(..., description="Unique identifier (format: LAL-########)")
    license_id: str = Field(..., description="License pool ID reference")
    employee_id: str = Field(..., description="Employee ID reference")
    allocated_at: str = Field(..., description="Timestamp when allocated in ISO 8601 format")
    allocated_by: str = Field(..., description="Who allocated the license")
    is_active: bool = Field(default=True, description="Whether allocation is active")
    deallocated_at: Optional[str] = Field(None, description="Timestamp when deallocated in ISO 8601 format")
    
    def get_id(self) -> str:
        """Return the unique identifier for this allocation."""
        return self.id


class HardwareAsset(BaseModel):
    """Hardware asset inventory record."""
    
    id: str = Field(..., description="Unique identifier (format: VDB-HW-#####)")
    device_type: DeviceType = Field(..., description="Type of device")
    device_model: str = Field(..., description="Model name")
    purchase_date: str = Field(..., description="When device was purchased in ISO 8601 format")
    warehouse_location: WarehouseLocation = Field(..., description="Location of the device")
    condition: DeviceCondition = Field(default=DeviceCondition.NEW, description="Current condition")
    is_assigned: bool = Field(default=False, description="Whether device is assigned")
    
    def get_id(self) -> str:
        """Return the unique identifier for this asset."""
        return self.id


class AssetAssignment(BaseModel):
    """Hardware asset assignment to employee."""
    
    id: str = Field(..., description="Unique identifier (format: ASN-########)")
    asset_id: str = Field(..., description="Asset ID reference")
    employee_id: str = Field(..., description="Employee ID reference")
    assigned_at: str = Field(..., description="Timestamp when assigned in ISO 8601 format")
    assigned_by: str = Field(..., description="Who assigned the asset")
    is_active: bool = Field(default=True, description="Whether assignment is active")
    returned_at: Optional[str] = Field(None, description="Timestamp when returned in ISO 8601 format")
    
    def get_id(self) -> str:
        """Return the unique identifier for this assignment."""
        return self.id


# ============================================================================
# DATABASE MODELS
# ============================================================================

class ApprovalRequest(BaseModel):
    """Approval request in the workflow system"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "approval_requests"
    
    id: str = Field(..., description="Approval request ID")
    request_type: ApprovalRequestType = Field(..., description="Type of approval request")
    requester_id: str = Field(..., description="Requester's employee ID")
    approver_id: str = Field(..., description="Approver's employee ID")
    status: ApprovalRequestStatus = Field(..., description="Current status")
    urgency: ApprovalUrgency = Field(default=ApprovalUrgency.STANDARD, description="Urgency level")
    details: str = Field(..., description="Details of the request")
    ticket_id: Optional[str] = Field(None, description="Associated ticket ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    decided_at: Optional[datetime] = Field(None, description="Decision timestamp")
    approver_feedback: Optional[str] = Field(None, description="Feedback from approver")

    def get_id(self) -> str:
        """Return the ID of this approval request."""
        return self.id


class CoreBankingAccess(BaseModel):
    """Access records for core banking platform"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "core_banking_access"
    
    id: str = Field(..., description="Access record ID")
    employee_id: str = Field(..., description="Employee ID")
    access_level: GenericAccessLevel = Field(..., description="Access level")
    granted_at: datetime = Field(..., description="Grant timestamp")
    granted_by: str = Field(default="system", description="Who granted access")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[datetime] = Field(None, description="Revocation timestamp")

    def get_id(self) -> str:
        """Return the ID of this access record."""
        return self.id


class CustomerAccount(BaseModel):
    """Customer accounts in Core Banking system"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "customer_accounts"
    
    id: str = Field(..., description="Customer ID")
    account_number: str = Field(..., description="Account number")
    account_type: str = Field(..., description="Account type (checking, savings, credit_card, money_market)")
    status: str = Field(..., description="Account status (active, suspended, closed)")
    balance: float = Field(..., description="Current account balance")
    currency: str = Field(default="USD", description="Account currency")
    opened_date: str = Field(..., description="Date when account was opened (YYYY-MM-DD)")

    def get_id(self) -> str:
        """Return the ID of this customer account."""
        return self.id


class ActimizeAccess(BaseModel):
    """Access records for Actimize AML platform"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "actimize_access"
    
    id: str = Field(..., description="Access record ID")
    employee_id: str = Field(..., description="Employee ID")
    access_level: ActimizeAccessLevel = Field(..., description="Access level")
    granted_at: datetime = Field(..., description="Grant timestamp")
    granted_by: str = Field(default="system", description="Who granted access")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[datetime] = Field(None, description="Revocation timestamp")

    def get_id(self) -> str:
        """Return the ID of this access record."""
        return self.id


class QuantivateAccess(BaseModel):
    """Access records for Quantivate compliance system"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "quantivate_access"
    
    id: str = Field(..., description="Access record ID")
    employee_id: str = Field(..., description="Employee ID")
    role: QuantivateRole = Field(..., description="User role")
    granted_at: datetime = Field(..., description="Grant timestamp")
    granted_by: str = Field(default="system", description="Who granted access")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[datetime] = Field(None, description="Revocation timestamp")

    def get_id(self) -> str:
        """Return the ID of this access record."""
        return self.id


class ComplianceCase(BaseModel):
    """Compliance cases in Quantivate"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "compliance_cases"
    
    id: str = Field(..., description="Case ID")
    case_type: ComplianceCaseType = Field(..., description="Type of case")
    status: ComplianceCaseStatus = Field(..., description="Current status")
    created_at: datetime = Field(..., description="Creation timestamp")
    created_by: str = Field(..., description="Creator employee ID")
    description: str = Field(..., description="Case description")

    def get_id(self) -> str:
        """Return the ID of this case."""
        return self.id


class SnowflakeAccess(BaseModel):
    """Access records for Snowflake data warehouse"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "snowflake_access"
    
    id: str = Field(..., description="Access record ID")
    employee_id: str = Field(..., description="Employee ID")
    warehouse_role: SnowflakeWarehouseRole = Field(..., description="Warehouse role")
    database_name: Optional[str] = Field(None, description="Database name")
    granted_at: datetime = Field(..., description="Grant timestamp")
    granted_by: str = Field(default="system", description="Who granted access")
    is_temporary: bool = Field(default=False, description="Whether access is temporary")
    expires_at: Optional[datetime] = Field(None, description="Expiration timestamp")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[datetime] = Field(None, description="Revocation timestamp")

    def get_id(self) -> str:
        """Return the ID of this access record."""
        return self.id


class BIDashboard(BaseModel):
    """BI dashboard metadata"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "bi_dashboards"
    
    id: str = Field(..., description="Dashboard ID")
    platform: BIPlatform = Field(..., description="BI platform")
    dashboard_name: str = Field(..., description="Dashboard name")
    data_sources: str = Field(..., description="Comma-separated data sources")
    data_sensitivity: DataSensitivity = Field(..., description="Data sensitivity level")

    def get_id(self) -> str:
        """Return the ID of this dashboard."""
        return self.id


class BIDashboardAccess(BaseModel):
    """Access records for BI dashboards"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "bi_dashboard_access"
    
    id: str = Field(..., description="Access record ID")
    employee_id: str = Field(..., description="Employee ID")
    platform: BIPlatform = Field(..., description="BI platform")
    dashboard_id: str = Field(..., description="Dashboard ID")
    permission_level: BIPermissionLevel = Field(..., description="Permission level")
    granted_at: datetime = Field(..., description="Grant timestamp")
    granted_by: str = Field(default="system", description="Who granted access")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[datetime] = Field(None, description="Revocation timestamp")

    def get_id(self) -> str:
        """Return the ID of this access record."""
        return self.id


class AdminPanelAccess(BaseModel):
    """Access records for internal admin panel"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "admin_panel_access"
    
    id: str = Field(..., description="Access record ID")
    employee_id: str = Field(..., description="Employee ID")
    access_level: GenericAccessLevel = Field(..., description="Access level")
    business_justification: str = Field(..., description="Business justification for audit")
    granted_at: datetime = Field(..., description="Grant timestamp")
    granted_by: str = Field(default="system", description="Who granted access")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[datetime] = Field(None, description="Revocation timestamp")

    def get_id(self) -> str:
        """Return the ID of this access record."""
        return self.id


class GitHubRepository(BaseModel):
    """GitHub repository metadata"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "github_repositories"
    
    id: str = Field(..., description="Repository ID")
    repository_name: str = Field(..., description="Repository name")
    description: str = Field(..., description="Repository description")
    is_private: bool = Field(default=True, description="Whether repository is private")

    def get_id(self) -> str:
        """Return the ID of this repository."""
        return self.id


class GitHubAccess(BaseModel):
    """Access records for GitHub repositories"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "github_access"
    
    id: str = Field(..., description="Access record ID")
    employee_id: str = Field(..., description="Employee ID")
    repository_name: str = Field(..., description="Repository name")
    access_level: GitHubAccessLevel = Field(..., description="Access level")
    granted_at: datetime = Field(..., description="Grant timestamp")
    granted_by: str = Field(default="system", description="Who granted access")
    is_active: bool = Field(default=True, description="Whether access is active")
    revoked_at: Optional[datetime] = Field(None, description="Revocation timestamp")

    def get_id(self) -> str:
        """Return the ID of this access record."""
        return self.id


class ProcurementOrder(BaseModel):
    """Hardware procurement orders"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "procurement_orders"
    
    id: str = Field(..., description="Order ID")
    device_type: str = Field(..., description="Device type ordered")
    device_model: str = Field(..., description="Device model")
    quantity: int = Field(..., description="Quantity ordered")
    ship_to_location: str = Field(..., description="Shipping address")
    requester_id: str = Field(..., description="Requester employee ID")
    ticket_id: Optional[str] = Field(None, description="Associated ticket ID")
    status: ProcurementOrderStatus = Field(default=ProcurementOrderStatus.PENDING, description="Order status")
    created_at: datetime = Field(..., description="Creation timestamp")
    expected_delivery_date: datetime = Field(..., description="Expected delivery date")

    def get_id(self) -> str:
        """Return the ID of this order."""
        return self.id


class EmailNotification(BaseModel):
    """Email notifications sent to employees"""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, validate_assignment=True)
    table_name: ClassVar[str] = "email_notifications"
    
    id: str = Field(..., description="Notification ID")
    recipient_id: str = Field(..., description="Recipient employee ID")
    notification_type: NotificationType = Field(..., description="Type of notification")
    subject: str = Field(..., description="Email subject")
    body: str = Field(..., description="Email body")
    ticket_id: Optional[str] = Field(None, description="Associated ticket ID")
    priority: EmailPriority = Field(default=EmailPriority.NORMAL, description="Email priority")
    cc_emails: Optional[str] = Field(None, description="CC email addresses (comma-separated)")
    sent_at: datetime = Field(..., description="Sent timestamp")
    delivery_status: str = Field(default="queued", description="Delivery status")

    def get_id(self) -> str:
        """Return the ID of this notification."""
        return self.id
