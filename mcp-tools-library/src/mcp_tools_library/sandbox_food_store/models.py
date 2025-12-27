from __future__ import annotations
from datetime import date, datetime, time
from decimal import Decimal
from enum import Enum
from typing import ClassVar, List, Optional

from pydantic import BaseModel, ConfigDict, Field

# =========================
# Enums
# =========================

class CaseStatus(str, Enum):
    NEW = "New"
    IN_PROGRESS = "In Progress"
    ON_HOLD = "On Hold"
    WAITING_ON_CUSTOMER = "Waiting on Customer"
    WAITING_ON_VENDOR = "Waiting on Vendor"
    ESCALATED = "Escalated"
    RESOLVED = "Resolved"
    CLOSED = "Closed"


class CasePriority(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class CaseType(str, Enum):
    FACILITIES_EQUIPMENT = "Facilities & Equipment"
    RETAIL_IT_POS = "Retail IT & POS"
    SUPPLY_CHAIN_INVENTORY = "Supply Chain & Inventory"
    HR_PEOPLE_OPERATIONS = "HR & People Operations"
    SAFETY_COMPLIANCE = "Safety & Compliance"
    STORE_OPERATIONS_SUPPORT = "Store Operations Support"


class CaseOrigin(str, Enum):
    PORTAL = "Portal"
    MOBILE = "Mobile"
    EMAIL = "Email"
    PHONE = "Phone"


class ResolutionCategory(str, Enum):
    RESOLVED_REMOTELY = "resolved_remotely"
    VENDOR_REPAIRED = "vendor_repaired"
    EQUIPMENT_REPLACED = "equipment_replaced"
    WORKAROUND_PROVIDED = "workaround_provided"
    INFORMATION_PROVIDED = "information_provided"
    ESCALATED_TO_VENDOR = "escalated_to_vendor"
    ESCALATED_TO_MANAGEMENT = "escalated_to_management"
    DENIED = "denied"
    DUPLICATE = "duplicate"
    CANCELLED = "cancelled"


class StoreOwnership(str, Enum):
    COMPANY_OPERATED = "company_operated"
    LICENSED = "licensed"


class StoreTier(str, Enum):
    FLAGSHIP = "flagship"
    HIGH_VOLUME = "high_volume"
    STANDARD = "standard"
    LOW_VOLUME = "low_volume"


class StoreFormat(str, Enum):
    CAFE = "cafe"
    DRIVE_THRU = "drive_thru"
    RESERVE = "reserve"
    EXPRESS = "express"
    LICENSED = "licensed"


class Region(str, Enum):
    NORTH_AMERICA = "north_america"
    EMEA = "emea"
    APAC = "apac"


class EquipmentCategory(str, Enum):
    BEVERAGE_EQUIPMENT = "beverage_equipment"
    REFRIGERATION = "refrigeration"
    FOOD_EQUIPMENT = "food_equipment"
    BUILDING_SYSTEMS = "building_systems"
    POS_HARDWARE = "pos_hardware"
    NETWORK = "network"
    SECURITY = "security"
    OTHER = "other"


class EquipmentType(str, Enum):
    ESPRESSO_MACHINE = "espresso_machine"
    BREWER = "brewer"
    BLENDER = "blender"
    REFRIGERATOR = "refrigerator"
    FREEZER = "freezer"
    ICE_MACHINE = "ice_machine"
    OVEN = "oven"
    HVAC = "hvac"
    POS_TERMINAL = "pos_terminal"
    CARD_READER = "card_reader"
    RECEIPT_PRINTER = "receipt_printer"
    ROUTER = "router"
    CAMERA = "camera"
    OTHER = "other"


class EquipmentCriticality(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class WarrantyStatus(str, Enum):
    """Warranty status enumeration."""
    IN_WARRANTY = "in_warranty"
    OUT_OF_WARRANTY = "out_of_warranty"
    EXTENDED_WARRANTY = "extended_warranty"
    NOT_APPLICABLE = "not_applicable"


class AssetStatus(str, Enum):
    ACTIVE = "Active"
    OUT_OF_SERVICE = "Out of Service"
    RETIRED = "Retired"


class ApprovalStatus(str, Enum):
    NOT_REQUIRED = "not_required"
    PENDING_STORE_MANAGER = "pending_store_manager"
    PENDING_DISTRICT_MANAGER = "pending_district_manager"
    PENDING_REGIONAL_DIRECTOR = "pending_regional_director"
    APPROVED = "approved"
    DENIED = "denied"


class SlaTier(str, Enum):
    CRITICAL_4HR = "critical_4hr"
    HIGH_8HR = "high_8hr"
    MEDIUM_48HR = "medium_48hr"
    LOW_5DAY = "low_5day"


class IncidentType(str, Enum):
    EQUIPMENT_MALFUNCTION = "equipment_malfunction"
    FOOD_SAFETY = "food_safety"
    WORKPLACE_INJURY = "workplace_injury"
    SECURITY_INCIDENT = "security_incident"
    HEALTH_INSPECTION = "health_inspection"
    ENVIRONMENTAL = "environmental"
    NOT_APPLICABLE = "not_applicable"


class ScheduleRequestType(str, Enum):
    SHIFT_SWAP = "shift_swap"
    TIME_OFF = "time_off"
    AVAILABILITY_CHANGE = "availability_change"
    COVERAGE_REQUEST = "coverage_request"
    NOT_APPLICABLE = "not_applicable"


class EmployeeRole(str, Enum):
    BARISTA = "barista"
    SHIFT_SUPERVISOR = "shift_supervisor"
    STORE_MANAGER = "store_manager"
    DISTRICT_MANAGER = "district_manager"
    REGIONAL_DIRECTOR = "regional_director"


class SafetyIncidentType(str, Enum):
    workplace_injury = "workplace_injury"
    near_miss = "near_miss"
    equipment_incident = "equipment_incident"
    security_incident = "security_incident"
    other = "other"


class WorkOrderStatus(str, Enum):
    NEW = "New"
    DISPATCHED = "Dispatched"
    SCHEDULED = "Scheduled"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class WorkOrderPriority(str, Enum):
    """Work order priority enumeration."""
    EMERGENCY = "Emergency"
    URGENT = "Urgent"
    STANDARD = "Standard"
    SCHEDULED = "Scheduled"


class WorkOrderType(str, Enum):
    """Work order type enumeration."""
    REPAIR = "repair"
    REPLACEMENT = "replacement"
    PREVENTIVE_MAINTENANCE = "preventive_maintenance"
    INSTALLATION = "installation"


class WorkOrderApproval(str, Enum):
    """Work order approval enumeration."""
    NOT_REQUIRED = "not_required"
    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"


class PrimaryTag(str, Enum):
    FACILITIES_EQUIPMENT = "facilities_equipment"
    RETAIL_IT_POS = "retail_it_pos"
    SUPPLY_CHAIN = "supply_chain"
    HR_PEOPLE_OPS = "hr_people_ops"
    SAFETY_COMPLIANCE = "safety_compliance"
    STORE_OPERATIONS = "store_operations"


class DeliveryStatus(str, Enum):
    SCHEDULED = "scheduled"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    PARTIAL = "partial"
    MISSED = "missed"
    CANCELLED = "cancelled"


class DeliveryIssueType(str, Enum):
    SHORT_SHIPMENT = "short_shipment"
    DAMAGED_PRODUCT = "damaged_product"
    WRONG_ITEMS = "wrong_items"
    LATE_DELIVERY = "late_delivery"
    MISSED_DELIVERY = "missed_delivery"
    NONE = "none"


class TimeCorrectionType(str, Enum):
    MISSED_CLOCK_IN = "missed_clock_in"
    MISSED_CLOCK_OUT = "missed_clock_out"
    INCORRECT_TIME = "incorrect_time"
    SHIFT_SWAP = "shift_swap"


class TimeCorrectionStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"


class TerminalStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    ERROR = "error"
    MAINTENANCE = "maintenance"


class NetworkDeviceStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"


class SafetyIncidentSeverity(str, Enum):
    NEAR_MISS = "near_miss"
    MINOR = "minor"
    MODERATE = "moderate"
    SERIOUS = "serious"


class SafetyIncidentStatus(str, Enum):
    REPORTED = "reported"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TemperatureAlertStatus(str, Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class CertificationType(str, Enum):
    FOOD_HANDLER = "food_handler"
    BARISTA_TRAINER = "barista_trainer"
    SHIFT_LEAD = "shift_lead"
    FIRST_AID = "first_aid"
    FIRE_SAFETY = "fire_safety"


class CertificationStatus(str, Enum):
    ACTIVE = "active"
    EXPIRING_SOON = "expiring_soon"
    EXPIRED = "expired"


class ApprovalRequestType(str, Enum):
    REPAIR_COST = "repair_cost"
    EQUIPMENT_REPLACEMENT = "equipment_replacement"
    TIME_CORRECTION = "time_correction"
    EMERGENCY_ORDER = "emergency_order"
    PRIORITY_UPGRADE = "priority_upgrade"
    POLICY_EXCEPTION = "policy_exception"
    CAPITAL_PROJECT = "capital_project"


class VendorServiceType(str, Enum):
    ESPRESSO_SERVICE = "espresso_service"
    REFRIGERATION = "refrigeration"
    HVAC = "hvac"
    PLUMBING = "plumbing"
    ELECTRICAL = "electrical"
    POS_HARDWARE = "pos_hardware"
    NETWORK = "network"
    PEST_CONTROL = "pest_control"
    GENERAL_FACILITIES = "general_facilities"


class EmploymentStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    TERMINATED = "terminated"
    ON_LEAVE = "on_leave"


class CredentialProvisioningStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    NOT_APPLICABLE = "not_applicable"


class ShiftSwapStatus(str, Enum):
    """Overall status of a shift swap request."""
    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"
    CANCELLED = "cancelled"


# =========================
# Models - SAP
# =========================

class Delivery(BaseModel):
    """Delivery model from SAP."""

    table_name: ClassVar[str] = "deliveries"

    id: str = Field(..., description="Delivery ID")
    po_number: str = Field(..., description="Purchase order number")
    store_number: str = Field(..., description="Store number")
    status: DeliveryStatus = Field(..., description="Delivery status")
    scheduled_date: datetime = Field(..., description="Scheduled delivery date")
    actual_delivery_date: Optional[datetime] = Field(None, description="Actual delivery date")
    carrier: Optional[str] = Field(None, description="Carrier name")
    tracking_number: Optional[str] = Field(None, description="Tracking number")
    total_items: int = Field(..., description="Total number of items")
    items_received: Optional[int] = Field(None, description="Number of items received")
    issue_type: DeliveryIssueType = Field(DeliveryIssueType.NONE, description="Delivery issue type")
    credit_requested: bool = Field(False, description="Whether credit was requested")
    credit_amount: Optional[Decimal] = Field(None, description="Credit amount requested")

    def get_id(self) -> str:
        return self.id


class InventoryLevel(BaseModel):
    """Inventory level model from SAP."""

    table_name: ClassVar[str] = "inventory_levels"

    id: str = Field(..., description="Inventory record ID")
    store_number: str = Field(..., description="Store number")
    product_sku: str = Field(..., description="Product SKU")
    product_name: str = Field(..., description="Product name")
    current_quantity: int = Field(..., description="Current quantity on hand")
    minimum_threshold: int = Field(..., description="Minimum required quantity")
    is_critical_item: bool = Field(False, description="Whether item is critical")
    days_supply: Optional[int] = Field(None, description="Estimated days of supply remaining")
    last_updated: datetime = Field(..., description="Last inventory update timestamp")

    def get_id(self) -> str:
        return self.id


# =========================
# Salesforce
# =========================

class Account(BaseModel):
    """Account model from Salesforce."""

    table_name: ClassVar[str] = "accounts"
    
    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Account name")
    account_number: str = Field(..., description="Account number")
    store_format: StoreFormat = Field(..., description="Store format")
    ownership_model: StoreOwnership = Field(..., description="Ownership model")
    store_tier: StoreTier = Field(..., description="Store tier")
    district: str = Field(..., description="District")
    region: Region = Field(..., description="Region")
    operating_hours: str = Field(..., description="Operating hours")
    daily_transaction_volume: Optional[int] = Field(None, description="Daily transaction volume")
    store_manager_id: Optional[str] = Field(None, description="Store manager ID")
    district_manager_id: Optional[str] = Field(None, description="District manager ID")
    facilities_vendor_id: Optional[str] = Field(None, description="Facilities vendor ID")
    hvac_vendor_id: Optional[str] = Field(None, description="HVAC vendor ID")
    refrigeration_vendor_id: Optional[str] = Field(None, description="Refrigeration vendor ID")
    last_health_inspection_date: Optional[datetime] = Field(None, description="Last health inspection date")
    health_inspection_score: Optional[int] = Field(None, description="Health inspection score")

    def get_id(self) -> str:
        return self.id


class Contact(BaseModel):
    """Contact model from Salesforce."""

    table_name: ClassVar[str] = "contacts"
    
    id: str = Field(..., description="Unique identifier")
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    email: str = Field(..., description="Email address")
    employee_id: str = Field(..., description="Employee ID")
    role: EmployeeRole = Field(..., description="Employee role")
    store_id: Optional[str] = Field(None, description="Store ID")
    hire_date: datetime = Field(..., description="Hire date")
    manager_id: Optional[str] = Field(None, description="Manager ID")

    def get_id(self) -> str:
        return self.id


class Case(BaseModel):
    """Case model from Salesforce."""

    table_name: ClassVar[str] = "cases"
    
    id: str = Field(..., description="Unique identifier")
    case_number: str = Field(..., description="Case number")
    type: CaseType = Field(..., description="Case type")
    reason: str = Field(..., description="Reason for case")
    priority: CasePriority = Field(CasePriority.MEDIUM, description="Case priority")
    status: CaseStatus = Field(CaseStatus.NEW, description="Case status")
    origin: CaseOrigin = Field(CaseOrigin.PORTAL, description="Case origin")
    contact_id: str = Field(..., description="Contact ID")
    account_id: str = Field(..., description="Account ID")
    store_number: str = Field(..., description="Store number")
    equipment_asset_id: Optional[str] = Field(None, description="Equipment asset ID")
    store_down: bool = Field(False, description="Whether store is down")
    vendor_required: bool = Field(False, description="Whether vendor is required")
    vendor_dispatched: bool = Field(False, description="Whether vendor was dispatched")
    resolution_category: Optional[ResolutionCategory] = Field(None, description="Resolution category")
    store_ownership: StoreOwnership = Field(..., description="Store ownership")
    store_tier: StoreTier = Field(..., description="Store tier")
    equipment_category: Optional[EquipmentCategory] = Field(None, description="Equipment category")
    warranty_status: Optional[WarrantyStatus] = Field(None, description="Warranty status")
    estimated_repair_cost: Optional[Decimal] = Field(None, description="Estimated repair cost")
    approved_repair_cost: Optional[Decimal] = Field(None, description="Approved repair cost")
    approval_status: ApprovalStatus = Field(ApprovalStatus.NOT_REQUIRED, description="Approval status")
    approver_id: Optional[str] = Field(None, description="Approver ID")
    work_order_id: Optional[str] = Field(None, description="Work order ID")
    sla_tier: Optional[SlaTier] = Field(None, description="SLA tier")
    incident_type: IncidentType = Field(IncidentType.NOT_APPLICABLE, description="Incident type")
    region: Region = Field(..., description="Region")
    delivery_po_number: Optional[str] = Field(None, description="Delivery PO number")
    time_punch_date: Optional[datetime] = Field(None, description="Time punch date")
    schedule_request_type: ScheduleRequestType = Field(ScheduleRequestType.NOT_APPLICABLE, description="Schedule request type")
    primary_tag: PrimaryTag = Field(..., description="Primary tag")
    created_date: datetime = Field(..., description="Created date")
    closed_date: Optional[datetime] = Field(None, description="Closed date")
    pattern_incident_id: Optional[str] = Field(None, description="Links related cases for multi-store pattern incidents. References parent case ID for regional incidents.")

    def get_id(self) -> str:
        return self.id


class Asset(BaseModel):
    """Asset model from Salesforce."""

    table_name: ClassVar[str] = "assets"

    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Asset name")
    serial_number: Optional[str] = Field(None, description="Serial number")
    asset_tag: str = Field(..., description="Asset tag")
    status: AssetStatus = Field(AssetStatus.ACTIVE, description="Asset status")
    account_id: str = Field(..., description="Account identifier")
    store_number: str = Field(..., description="Store number")
    equipment_type: EquipmentType = Field(..., description="Equipment type")
    equipment_category: EquipmentCategory = Field(..., description="Equipment category")
    manufacturer: Optional[str] = Field(None, description="Manufacturer")
    model_number: Optional[str] = Field(None, description="Model number")
    install_date: datetime = Field(..., description="Installation date")
    purchase_date: datetime = Field(..., description="Purchase date")
    warranty_expiration: Optional[datetime] = Field(None, description="Warranty expiration date")
    extended_warranty: bool = Field(False, description="Extended warranty flag")
    last_service_date: Optional[datetime] = Field(None, description="Last service date")
    service_vendor_id: Optional[str] = Field(None, description="Service vendor ID")
    criticality: EquipmentCriticality = Field(..., description="Equipment criticality")
    age_months: Optional[int] = Field(None, description="Age in months")
    total_service_calls: int = Field(0, description="Total service calls")

    def get_id(self) -> str:
        """Return the unique identifier for this asset."""
        return self.id


class WorkOrder(BaseModel):
    """Work order model from Salesforce."""

    table_name: ClassVar[str] = "work_orders"

    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Work order name")
    case_id: str = Field(..., description="Case identifier")
    store_id: str = Field(..., description="Store identifier")
    store_number: str = Field(..., description="Store number")
    asset_id: Optional[str] = Field(None, description="Asset identifier")
    vendor_id: str = Field(..., description="Vendor identifier")
    status: WorkOrderStatus = Field(WorkOrderStatus.NEW, description="Work order status")
    priority: WorkOrderPriority = Field(..., description="Work order priority")
    work_type: WorkOrderType = Field(..., description="Work type")
    estimated_cost: Optional[Decimal] = Field(None, description="Estimated cost")
    actual_cost: Optional[Decimal] = Field(None, description="Actual cost")
    scheduled_date: Optional[datetime] = Field(None, description="Scheduled date")
    completed_date: Optional[datetime] = Field(None, description="Completed date")
    approval_status: WorkOrderApproval = Field(WorkOrderApproval.NOT_REQUIRED, description="Approval status")
    approved_by_id: Optional[str] = Field(None, description="Approved by employee ID")
    created_date: datetime = Field(..., description="Created date")

    def get_id(self) -> str:
        """Return the unique identifier for this work order."""
        return self.id


# =========================
# Workday
# =========================

class Employee(BaseModel):
    """Employee model from Workday."""

    table_name: ClassVar[str] = "employees"

    employee_id: str = Field(..., description="Employee identifier (EMP-########)")
    email: str = Field(..., description="Employee email address")
    first_name: str = Field(..., description="Employee first name")
    last_name: str = Field(..., description="Employee last name")
    role: EmployeeRole = Field(..., description="Employee role")
    store_number: Optional[str] = Field(None, description="Store number (STR-########)")
    hire_date: datetime = Field(..., description="Hire date")
    manager_employee_id: Optional[str] = Field(None, description="Manager employee ID")
    district_manager_employee_id: Optional[str] = Field(None, description="District manager employee ID")
    employment_status: EmploymentStatus = Field(EmploymentStatus.ACTIVE, description="Employment status")
    credential_provisioning_status: Optional[CredentialProvisioningStatus] = Field(
        CredentialProvisioningStatus.NOT_APPLICABLE, description="Tracks new hire system access provisioning status for POS, scheduling, and other systems."
    )

    def get_id(self) -> str:
        """Return the unique identifier for this employee."""
        return self.employee_id


class Certification(BaseModel):
    """Employee certification model from Workday."""

    table_name: ClassVar[str] = "certifications"

    id: str = Field(..., description="Unique identifier for the certification")
    employee_id: str = Field(..., description="Employee identifier (EMP-########)")
    certification_type: CertificationType = Field(..., description="Type of certification")
    status: CertificationStatus = Field(..., description="Current status of the certification")
    issue_date: datetime = Field(..., description="Date the certification was issued")
    expiration_date: Optional[datetime] = Field(None, description="Date the certification expires")

    def get_id(self) -> str:
        """Return the unique identifier for this certification."""
        return self.id


# =========================
# ServiceChannel
# =========================

class Vendor(BaseModel):
    """Vendor model from ServiceChannel."""

    table_name: ClassVar[str] = "vendors"
    
    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Vendor name")
    service_type: VendorServiceType = Field(..., description="Service type")
    region: Region = Field(..., description="Region")
    contact_phone: str = Field(..., description="Contact phone")
    emergency_phone: Optional[str] = Field(None, description="Emergency phone")
    sla_response_hours: int = Field(..., description="SLA response hours")
    is_active: bool = Field(True, description="Whether vendor is active")

    def get_id(self) -> str:
        return self.id


class VendorData(BaseModel):
    """Simplified vendor data for API responses."""
    
    id: str = Field(..., description="Vendor ID")
    name: str = Field(..., description="Vendor name")
    service_type: str = Field(..., description="Service type")
    contact_phone: str = Field(..., description="Contact phone")
    emergency_phone: Optional[str] = Field(None, description="Emergency phone")
    sla_response_hours: int = Field(..., description="SLA response hours")


# =========================
# Kronos
# =========================

class ShiftSchedule(BaseModel):
    """Employee scheduled shift from Kronos."""

    table_name: ClassVar[str] = "shift_schedules"

    id: str = Field(..., description="Shift schedule ID (SHF-########)")
    employee_id: str = Field(..., description="Employee ID (EMP-########)")
    store_number: str = Field(..., description="Store number (STR-########)")
    shift_date: datetime = Field(..., description="Scheduled shift date")
    start_time: str = Field(..., description="Shift start time")
    end_time: str = Field(..., description="Shift end time")
    position: str = Field(..., description="Assigned position")
    is_scheduled: bool = Field(True, description="Whether shift is active")

    def get_id(self) -> str:
        return self.id


class TimePunch(BaseModel):
    """Actual clock-in / clock-out record from Kronos."""

    table_name: ClassVar[str] = "time_punches"

    id: str = Field(..., description="Time punch ID (PNC-########)")
    employee_id: str = Field(..., description="Employee ID")
    store_number: str = Field(..., description="Store number")
    punch_date: datetime = Field(..., description="Date of punch")
    punch_in: Optional[str] = Field(None, description="Clock-in time")
    punch_out: Optional[str] = Field(None, description="Clock-out time")
    hours_worked: Optional[int] = Field(None, description="Calculated hours worked")

    def get_id(self) -> str:
        return self.id


class TimeCorrection(BaseModel):
    """Requested correction for a time punch from Kronos."""

    table_name: ClassVar[str] = "time_corrections"

    id: str = Field(..., description="Correction ID (COR-########)")
    employee_id: str = Field(..., description="Employee ID")
    store_number: str = Field(..., description="Store number")
    correction_date: datetime = Field(..., description="Date being corrected")
    correction_type: TimeCorrectionType = Field(..., description="Type of correction")
    original_time: Optional[str] = Field(None, description="Original incorrect time")
    correct_time: str = Field(..., description="Corrected time")
    reason: str = Field(..., description="Reason for correction")
    status: TimeCorrectionStatus = Field(TimeCorrectionStatus.PENDING, description="Current correction status")
    approver_id: Optional[str] = Field(None, description="Approving manager employee ID")
    approved_date: Optional[datetime] = Field(None, description="Approval timestamp")

    def get_id(self) -> str:
        return self.id


class ShiftSwapRequest(BaseModel):
    """Shift swap request between employees (not in schema, custom model)."""

    table_name: ClassVar[str] = "shift_swap_requests"
     
    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., description="Swap request ID (SWP-########)")
    requesting_employee_id: str = Field(..., description="Employee initiating the swap")
    target_employee_id: str = Field(..., description="Employee receiving the swap request")
    requesting_store: str = Field(..., description="Store of requesting employee")
    target_store: str = Field(..., description="Store of target employee")
    original_shift_date: datetime = Field(..., description="Original shift date")
    swap_shift_date: datetime = Field(..., description="Requested swap shift date")
    status: ShiftSwapStatus = Field(..., description="Overall swap status")
    created_date: datetime = Field(..., description="Request creation timestamp")
    requesting_store_approval: ApprovalStatus = Field(..., description="Requesting store approval status")
    target_store_approval: ApprovalStatus = Field(..., description="Target store approval status")

    def get_id(self) -> str:
        return self.id


# =========================
# NCR / Meraki
# =========================

class POSTerminal(BaseModel):
    """POS terminal model from NCR."""

    table_name: ClassVar[str] = "pos_terminals"
    
    id: str = Field(..., description="Unique identifier")
    terminal_id: str = Field(..., description="Terminal ID")
    store_number: str = Field(..., description="Store number")
    status: TerminalStatus = Field(TerminalStatus.ONLINE, description="Terminal status")
    software_version: str = Field(..., description="Software version")
    last_transaction: Optional[datetime] = Field(None, description="Last transaction timestamp")
    card_reader_status: TerminalStatus = Field(TerminalStatus.ONLINE, description="Card reader status")
    receipt_printer_status: TerminalStatus = Field(TerminalStatus.ONLINE, description="Receipt printer status")
    scanner_status: TerminalStatus = Field(TerminalStatus.ONLINE, description="Scanner status")

    def get_id(self) -> str:
        return self.id


class POSSoftwareUpdate(BaseModel):
    """Pending or deferred software update for POS terminal."""
    
    table_name: ClassVar[str] = "pos_software_updates"
    
    id: str = Field(..., description="Software update record ID.")
    terminal_id: str = Field(..., description="Terminal ID associated with the update.")
    store_number: str = Field(..., description="Store number where terminal is located.")
    update_version: str = Field(..., description="Target software version.")
    update_type: str = Field(..., description="Update type: mandatory (security) or optional (feature).")
    can_defer: bool = Field(..., description="Whether update can be deferred.")
    scheduled_time: datetime = Field(..., description="Scheduled update execution time.")
    estimated_downtime_minutes: int = Field(..., description="Expected terminal downtime during update.")
    status: str = Field(..., description="Update status (pending, deferred, completed).")
    defer_until: Optional[datetime] = Field(None, description="Maximum allowed deferral date for optional updates.")

    def get_id(self) -> str:
        return self.id


class NetworkDevice(BaseModel):
    """Network device model from Meraki."""

    table_name: ClassVar[str] = "network_devices"

    id: str = Field(..., description="Unique identifier")
    device_serial: str = Field(..., description="Device serial number")
    store_number: str = Field(..., description="Store number")
    device_type: str = Field(..., description="Device type")
    status: NetworkDeviceStatus = Field(NetworkDeviceStatus.ONLINE, description="Device status")
    uptime_hours: Optional[int] = Field(None, description="Uptime in hours")
    clients_connected: Optional[int] = Field(None, description="Number of connected clients")
    last_seen: Optional[datetime] = Field(None, description="Last seen timestamp")

    def get_id(self) -> str:
        """Return the unique identifier for this network device."""
        return self.id


# =========================
# Food Safety
# =========================

class TemperatureLog(BaseModel):
    """Temperature log model from Food Safety System."""

    table_name: ClassVar[str] = "temperature_logs"
    
    id: str = Field(..., description="Unique identifier")
    asset_id: str = Field(..., description="Asset ID")
    store_number: str = Field(..., description="Store number")
    timestamp: datetime = Field(..., description="Timestamp")
    current_temp_f: int = Field(..., description="Current temperature in Fahrenheit")
    required_temp_min_f: int = Field(..., description="Required minimum temperature in Fahrenheit")
    required_temp_max_f: int = Field(..., description="Required maximum temperature in Fahrenheit")
    is_deviation: bool = Field(False, description="Whether temperature is in deviation")
    alert_status: Optional[TemperatureAlertStatus] = Field(None, description="Alert status")
    deviation_duration_minutes: Optional[int] = Field(None, description="Deviation duration in minutes")

    def get_id(self) -> str:
        return self.id


class ProductDisposition(BaseModel):
    """Product disposition model from Food Safety System."""

    table_name: ClassVar[str] = "product_dispositions"
    
    id: str = Field(..., description="Unique identifier")
    store_number: str = Field(..., description="Store number")
    case_id: Optional[str] = Field(None, description="Associated case ID")
    disposition_date: datetime = Field(..., description="Disposition date")
    reason: str = Field(..., description="Reason for disposition")
    products_disposed: str = Field(..., description="Products disposed")
    quantity: int = Field(..., description="Quantity disposed")
    estimated_value: Optional[Decimal] = Field(None, description="Estimated value")

    def get_id(self) -> str:
        return self.id


# =========================
# Safety / Approval / KB
# =========================

class SafetyIncident(BaseModel):
    """Safety incident model from Safety System."""

    table_name: ClassVar[str] = "safety_incidents"

    id: str = Field(..., description="Unique identifier")
    store_number: str = Field(..., description="Store number")
    case_id: Optional[str] = Field(None, description="Associated case ID")
    incident_type: IncidentType = Field(..., description="Incident type")
    severity: SafetyIncidentSeverity = Field(..., description="Incident severity")
    status: SafetyIncidentStatus = Field(SafetyIncidentStatus.REPORTED, description="Incident status")
    reporter_employee_id: str = Field(..., description="Reporter employee ID")
    injured_employee_id: Optional[str] = Field(None, description="Injured employee ID")
    incident_date: datetime = Field(..., description="Incident date")
    workers_comp_initiated: bool = Field(False, description="Whether workers comp was initiated")
    police_report_number: Optional[str] = Field(None, description="External police case/report number for security incidents (break-ins, burglaries, theft).")

    def get_id(self) -> str:
        return self.id


class ApprovalRequest(BaseModel):
    """Approval request model from Approval System."""

    table_name: ClassVar[str] = "approval_requests"
    
    id: str = Field(..., description="Unique identifier")
    request_type: ApprovalRequestType = Field(..., description="Request type")
    requester_employee_id: str = Field(..., description="Requester employee ID")
    approver_employee_id: str = Field(..., description="Approver employee ID")
    case_id: Optional[str] = Field(None, description="Associated case ID")
    amount: Optional[Decimal] = Field(None, description="Approval amount")
    status: ApprovalStatus = Field(ApprovalStatus.PENDING_STORE_MANAGER, description="Approval status")
    created_date: datetime = Field(..., description="Created date")
    decision_date: Optional[datetime] = Field(None, description="Decision date")

    def get_id(self) -> str:
        return self.id


class KnowledgeBaseArticle(BaseModel):
    """Knowledge base article model from Knowledge Base."""

    table_name: ClassVar[str] = "kb_articles"
    
    id: str = Field(..., description="Unique identifier")
    title: str = Field(..., description="Article title")
    content: str = Field(..., description="Article content")
    tags: List[str] = Field(..., description="Article tags")

    def get_id(self) -> str:
        return self.id


# =========================
# Cost Policies
# =========================

class RepairCostPolicy(BaseModel):
    """Reference repair cost policy for equipment types."""

    model_config = ConfigDict(extra="forbid")

    table_name: ClassVar[str] = "repair_cost_policies"

    id: str = Field(..., description="Policy record ID.")
    asset_type: EquipmentType = Field(
        ..., description="Equipment type this policy applies to."
    )

    estimated_cost_min: Decimal = Field(
        ..., description="Minimum estimated repair cost."
    )
    estimated_cost_max: Decimal = Field(
        ..., description="Maximum estimated repair cost."
    )

    labor_hours: int = Field(
        ..., ge=1, description="Estimated labor hours."
    )

    typical_parts: List[str] = Field(
        default_factory=list,
        description="Typical parts required for this repair.",
    )

    def get_id(self) -> str:
        return self.id


class ReplacementCostPolicy(BaseModel):
    """Reference replacement cost policy for equipment types."""

    model_config = ConfigDict(extra="forbid")

    table_name: ClassVar[str] = "replacement_cost_policies"

    id: str = Field(..., description="Policy record ID")
    asset_type: EquipmentType = Field(..., description="Equipment type this policy applies to")

    replacement_cost: Decimal = Field(..., description="Cost of replacement equipment")
    installation_cost_pct: Decimal = Field(
        ..., description="Installation cost as percentage (0–1)."
    )

    lead_time_days: int = Field(..., ge=1, description="Lead time in days for replacement")

    def get_id(self) -> str:
        return self.id
