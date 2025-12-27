from datetime import datetime
from decimal import Decimal
from typing import ClassVar, List, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator
from enum import Enum


class CustomerType(str, Enum):
    individual = "individual"
    business = "business"


class AccountStatus(str, Enum):
    active = "active"
    suspended = "suspended"
    closed = "closed"


class AccountStanding(str, Enum):
    good = "good"
    delinquent = "delinquent"
    collections = "collections"


class CreditStatus(str, Enum):
    approved = "approved"
    limited = "limited"
    blocked = "blocked"


class PaymentMethodType(str, Enum):
    """Payment method type values."""
    CREDIT_CARD = "Credit Card"
    DEBIT_CARD = "Debit Card"
    BANK_ACCOUNT_ACH = "Bank Account (ACH)"
    PREPAID_CARD = "Prepaid Card"


class PaymentStatus(str, Enum):
    """Payment status values."""
    PAID = "Paid"
    PENDING = "Pending"
    FAILED = "Failed"
    REFUNDED = "Refunded"


class ServiceType(str, Enum):
    mobile = "Mobile Service"
    home_internet = "Home Internet"


class ActivationStatus(str, Enum):
    pending = "Pending"
    active = "Active"
    failed = "Failed"


class ModificationStatus(str, Enum):
    """Account modification status enumeration."""

    PENDING = "Pending"
    APPROVED = "Approved"
    COMPLETED = "Completed"
    REJECTED = "Rejected"
    CANCELLED = "Cancelled"


class LineStatus(str, Enum):
    pending_activation = "Pending Activation"
    active = "Active"
    suspended = "Suspended"
    cancelled = "Cancelled"


class NetworkStatus(str, Enum):
    operational = "Operational"
    degraded = "Degraded Service"
    outage = "Service Outage"


class ServiceAvailability(str, Enum):
    available = "Available"
    unavailable = "Unavailable"
    limited = "Limited"


class DeviceStatus(str, Enum):
    active = "Active"
    replaced = "Replaced"
    retired = "Retired"


class WarrantyStatus(str, Enum):
    active = "Active"
    expired = "Expired"


class ProtectionPlanStatus(str, Enum):
    active = "Active"
    expired = "Expired"
    none = "None"


class DeviceCondition(str, Enum):
    excellent = "Excellent"
    good = "Good"
    fair = "Fair"
    poor = "Poor"
    damaged = "Damaged"


class DeviceCategory(str, Enum):
    smartphone = "Smartphone"
    tablet = "Tablet"
    modem = "Modem"


class ChargeType(str, Enum):
    """Charge type enumeration."""

    MONTHLY_SERVICE_CHARGE = "Monthly Service Charge"
    DEVICE_INSTALLMENT_PAYMENT = "Device Installment Payment"
    ACTIVATION_FEE = "Activation Fee"
    UPGRADE_FEE = "Upgrade Fee"
    EARLY_TERMINATION_FEE = "Early Termination Fee"
    OVERAGE_CHARGE = "Overage Charge"
    ROAMING_CHARGE = "Roaming Charge"
    EQUIPMENT_RENTAL_FEE = "Equipment Rental Fee"
    PRORATED_CHARGE = "Prorated Charge"
    CREDIT_ADJUSTMENT = "Credit/Adjustment"


class BillingCycle(str, Enum):
    """Billing cycle enumeration."""

    MONTHLY_STANDARD = "Monthly (standard)"
    PREPAID = "Prepaid (pay in advance)"


class MobilePlanType(str, Enum):
    """Mobile plan type enumeration."""

    INDIVIDUAL_PLAN = "Individual Plan"
    FAMILY_PLAN_SHARED = "Family Plan (shared data)"
    FAMILY_PLAN_INDIVIDUAL = "Family Plan (individual line data)"
    PREPAID_PLAN = "Prepaid Plan"
    BUSINESS_PLAN = "Business Plan"


class MobilePlanTier(str, Enum):
    """Mobile plan tier enumeration."""

    BASIC = "Basic (limited data, 2-5 GB)"
    STANDARD = "Standard (moderate data, 10-25 GB)"
    PREMIUM = "Premium (unlimited data)"
    BUSINESS_STANDARD = "Business Standard"
    BUSINESS_PREMIUM = "Business Premium"


class HomeInternetSpeedTier(str, Enum):
    """Home internet speed tier enumeration."""

    BASIC = "Basic (25-50 Mbps)"
    STANDARD = "Standard (100-200 Mbps)"
    PREMIUM = "Premium (500+ Mbps)"
    GIGABIT = "Gigabit (1000+ Mbps)"


class ContractTerm(str, Enum):
    """Contract term enumeration."""

    MONTH_TO_MONTH = "Month-to-Month (no contract)"
    TWELVE_MONTH = "12-Month Contract"
    TWENTY_FOUR_MONTH = "24-Month Contract"
    THIRTY_SIX_MONTH = "36-Month Contract"


class CustomerProfile(BaseModel):
    """Customer profile record stored in CRM."""

    customer_profile_id: str = Field(
        ...,
        description="Unique customer profile identifier."
    )

    customer_type: CustomerType = Field(
        ...,
        description="Customer type."
    )

    account_status: AccountStatus = Field(
        ...,
        description="Current account status."
    )

    account_standing: AccountStanding = Field(
        ...,
        description="Financial standing of the account."
    )

    credit_status: CreditStatus = Field(
        ...,
        description="Customer credit status."
    )

    service_region: str = Field(
        ...,
        description="Service region assigned to the customer."
    )

    billing_address_line1: str = Field(
        ...,
        description="Billing address line 1."
    )

    billing_address_line2: Optional[str] = Field(
        None,
        description="Billing address line 2."
    )

    billing_city: str = Field(
        ...,
        description="Billing city."
    )

    billing_state: str = Field(
        ...,
        description="Billing state or province."
    )

    billing_zip: str = Field(
        ...,
        description="Billing ZIP or postal code."
    )

    preferences_paperless_billing: bool = Field(
        ...,
        description="Whether paperless billing is enabled."
    )

    preferences_communication_email: bool = Field(
        ...,
        description="Whether email communication is enabled."
    )

    preferences_communication_sms: bool = Field(
        ...,
        description="Whether SMS communication is enabled."
    )

    email: Optional[str] = Field(
        None,
        description="Primary email address."
    )

    phone: Optional[str] = Field(
        None,
        description="Primary phone number."
    )

    def get_id(self) -> str:
        return self.customer_profile_id

class ServiceActivation(BaseModel):
    """Service activation record."""

    activation_id: str = Field(
        ...,
        description="Unique service activation identifier."
    )

    customer_profile_id: str = Field(
        ...,
        description="Customer profile associated with the activation."
    )

    billing_account_id: Optional[str] = Field(
        None,
        description="Billing account associated with the activation."
    )

    service_type: ServiceType = Field(
        ...,
        description="Type of service being activated."
    )

    plan_id: str = Field(
        ...,
        description="Service plan identifier."
    )

    device_id: Optional[str] = Field(
        None,
        description="Assigned device identifier, if applicable."
    )

    activation_status: ActivationStatus = Field(
        ...,
        description="Current activation status."
    )

    activation_fee: Decimal = Field(
        ...,
        description="Activation fee charged for the service."
    )

    service_address_line1: Optional[str] = Field(
        None,
        description="Service address line 1."
    )

    service_city: Optional[str] = Field(
        None,
        description="Service city."
    )

    service_state: Optional[str] = Field(
        None,
        description="Service state."
    )

    service_zip: Optional[str] = Field(
        None,
        description="Service ZIP or postal code."
    )

    scheduled_activation_date: Optional[datetime] = Field(
        None,
        description="Scheduled service activation date."
    )

    def get_id(self) -> str:
        return self.activation_id


class ServiceLine(BaseModel):
    """Service line model."""

    model_config = ConfigDict(
        extra="forbid",
    )

    line_id: str = Field(..., description="Unique service line identifier")
    billing_account_id: str = Field(..., description="Associated billing account ID")
    customer_profile_id: str = Field(..., description="Associated customer profile ID")
    line_status: LineStatus = Field(..., description="Current line status")
    service_type: ServiceType = Field(..., description="Type of service")
    phone_number: Optional[str] = Field(None, description="Phone number for mobile service")
    plan_id: str = Field(..., description="Associated plan ID")
    device_id: Optional[str] = Field(None, description="Associated device ID")
    contract_end_date: Optional[datetime] = Field(None, description="Contract end date")
    service_address_line1: Optional[str] = Field(None, description="Service address line 1")
    service_address_line2: Optional[str] = Field(None, description="Service address line 2")
    service_city: Optional[str] = Field(None, description="Service address city")
    service_state: Optional[str] = Field(None, description="Service address state")
    service_zip: Optional[str] = Field(None, description="Service address ZIP code")
    activated_at: Optional[datetime] = Field(None, description="Service activation date")
    created_at: datetime = Field(..., description="Service line creation date")
    updated_at: datetime = Field(..., description="Last service line update date")

    def get_id(self) -> str:
        """Return the ID of this service line."""
        return self.line_id


class NetworkIncident(BaseModel):
    """Network incident affecting service availability."""

    incident_id: str = Field(
        ...,
        description="Unique network incident identifier."
    )

    incident_type: str = Field(
        ...,
        description="Type of network incident."
    )

    network_status: NetworkStatus = Field(
        ...,
        description="Current network status."
    )

    affected_region: str = Field(
        ...,
        description="Affected service region."
    )

    affected_city: Optional[str] = Field(
        None,
        description="Affected city."
    )

    affected_zip_codes: List[str] = Field(
        ...,
        description="List of affected ZIP codes."
    )

    service_type: ServiceType = Field(
        ...,
        description="Service type affected by the incident."
    )

    description: str = Field(
        ...,
        description="Human-readable incident description."
    )

    started_at: datetime = Field(
        ...,
        description="Incident start time."
    )

    resolved_at: Optional[datetime] = Field(
        None,
        description="Incident resolution time, if resolved."
    )

    def get_id(self) -> str:
        return self.incident_id


class CoverageArea(BaseModel):
    """Coverage information for a specific location."""

    coverage_id: str = Field(
        ...,
        description="Coverage area identifier."
    )

    city: Optional[str] = Field(
        None,
        description="City name."
    )

    state: Optional[str] = Field(
        None,
        description="State code."
    )

    zip_code: str = Field(
        ...,
        description="ZIP or postal code."
    )

    service_type: ServiceType = Field(
        ...,
        description="Service type."
    )

    service_availability: ServiceAvailability = Field(
        ...,
        description="Service availability status."
    )

    coverage_area: str = Field(
        ...,
        description="Coverage area classification."
    )

    service_region: str = Field(
        ...,
        description="Service region name."
    )

    def get_id(self) -> str:
        return self.coverage_id


class Device(BaseModel):
    device_id: str
    line_id: Optional[str]
    device_model: str
    device_manufacturer: str
    device_category: DeviceCategory
    imei: Optional[str]
    serial_number: Optional[str]
    device_status: DeviceStatus
    purchase_date: datetime
    warranty_status: WarrantyStatus
    device_protection_plan_status: ProtectionPlanStatus
    device_condition: DeviceCondition
    trade_in_value: float
    original_price: float

    def get_id(self) -> str:
        return self.device_id


class DeviceInventory(BaseModel):
    inventory_id: str
    device_model: str
    device_manufacturer: str
    device_category: DeviceCategory
    quantity_available: int
    unit_price: float
    is_active: bool

    def get_id(self) -> str:
        return self.inventory_id


class BillingAccount(BaseModel):
    """Billing account model from Amdocs."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
    )

    id: str = Field(..., description="Billing account identifier (BILL-########)")
    customer_profile_id: str = Field(..., description="Customer profile identifier")
    account_balance: Decimal = Field(..., description="Total account balance")
    current_balance: Decimal = Field(..., description="Current balance")
    past_due_amount: Decimal = Field(..., description="Past due amount")
    billing_cycle: BillingCycle = Field(..., description="Billing cycle type")
    billing_day: Optional[int] = Field(None, description="Day of month for billing")
    primary_payment_method_id: Optional[str] = Field(None, description="Primary payment method ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    def get_id(self) -> str:
        """Return the billing account ID."""
        return self.id


class BillingCharge(BaseModel):
    """Billing charge model from Amdocs."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
    )

    id: str = Field(..., description="Charge identifier (CHRG-########)")
    billing_account_id: str = Field(..., description="Billing account identifier")
    line_id: Optional[str] = Field(None, description="Service line identifier")
    charge_type: ChargeType = Field(..., description="Type of charge")
    amount: Decimal = Field(..., description="Charge amount")
    description: str = Field(..., description="Charge description")
    billing_period_start: Optional[datetime] = Field(None, description="Billing period start date")
    billing_period_end: Optional[datetime] = Field(None, description="Billing period end date")
    charged_at: datetime = Field(..., description="Charge timestamp")
    created_at: datetime = Field(..., description="Creation timestamp")

    def get_id(self) -> str:
        """Return the charge ID."""
        return self.id


class DeviceInstallmentPlan(BaseModel):
    """Device installment plan model from Amdocs."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
    )

    id: str = Field(..., description="Installment plan identifier")
    device_id: str = Field(..., description="Device identifier (DEV-########)")
    line_id: str = Field(..., description="Service line identifier (LINE-########)")
    billing_account_id: str = Field(..., description="Billing account identifier")
    original_device_price: Decimal = Field(..., description="Original device price")
    down_payment: int = Field(..., description="Down payment amount")
    monthly_payment_amount: Decimal = Field(..., description="Monthly payment amount")
    total_paid: Decimal = Field(..., description="Total amount paid so far")
    remaining_balance: Decimal = Field(..., description="Remaining balance")
    installments_remaining: int = Field(..., description="Number of installments remaining")
    total_installments: int = Field(..., description="Total number of installments")
    started_at: datetime = Field(..., description="Plan start date")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    def get_id(self) -> str:
        """Return the installment plan ID."""
        return self.id


class Plan(BaseModel):
    """Service plan model."""

    model_config = ConfigDict(
        extra="forbid",
    )

    id: str = Field(..., description="Unique plan identifier")
    plan_name: str = Field(..., description="Plan name")
    service_type: ServiceType = Field(..., description="Service type")
    mobile_plan_type: Optional[MobilePlanType] = Field(
        None, description="Mobile plan type for mobile services"
    )
    mobile_plan_tier: Optional[MobilePlanTier] = Field(
        None, description="Mobile plan tier for mobile services"
    )
    home_internet_speed_tier: Optional[HomeInternetSpeedTier] = Field(
        None, description="Home internet speed tier for home internet services"
    )
    monthly_price: Decimal = Field(..., description="Monthly price")
    data_limit_gb: Optional[int] = Field(None, description="Data limit in GB")
    is_unlimited_data: bool = Field(default=False, description="Whether plan has unlimited data")
    contract_term: Optional[ContractTerm] = Field(None, description="Contract term")
    is_promotional: bool = Field(default=False, description="Whether plan is promotional")
    promotional_price: Optional[float] = Field(None, description="Promotional price if applicable")
    promotion_end_date: Optional[datetime] = Field(
        None, description="Promotion end date if applicable"
    )
    is_active: bool = Field(default=True, description="Whether plan is active")
    created_at: datetime = Field(..., description="Plan creation date")
    updated_at: datetime = Field(..., description="Last plan update date")

    def get_id(self) -> str:
        """Return the ID of this plan."""
        return self.id

class AccountModification(BaseModel):
    """Account modification model."""

    model_config = ConfigDict(
        extra="forbid",
    )

    id: str = Field(..., description="Unique modification identifier")
    billing_account_id: str = Field(..., description="Associated billing account ID")
    customer_profile_id: str = Field(..., description="Associated customer profile ID")
    line_id: Optional[str] = Field(None, description="Associated service line ID if applicable")
    modification_type: str = Field(..., description="Type of modification")
    modification_status: ModificationStatus = Field(..., description="Current modification status")
    old_plan_id: Optional[str] = Field(None, description="Previous plan ID for plan changes")
    new_plan_id: Optional[str] = Field(None, description="New plan ID for plan changes")
    effective_date: Optional[datetime] = Field(None, description="When modification becomes effective")
    prorated_amount: Optional[float] = Field(None, description="Prorated amount if applicable")
    early_termination_fee: Optional[float] = Field(None, description="Early termination fee if applicable")
    requires_approval: bool = Field(default=False, description="Whether modification requires approval")
    approved_by: Optional[str] = Field(None, description="User who approved the modification")
    approved_at: Optional[datetime] = Field(None, description="Approval timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    created_at: datetime = Field(..., description="Modification creation date")
    updated_at: datetime = Field(..., description="Last modification update date")

    def get_id(self) -> str:
        """Return the ID of this account modification."""
        return self.id

class PaymentMethod(BaseModel):
    """Payment method record model."""

    table_name: ClassVar[str] = "payment_methods"

    id: str = Field(..., description="Unique identifier (PAYM-########)")
    billing_account_id: str = Field(..., description="Billing account identifier")
    payment_method_type: PaymentMethodType = Field(..., description="Type of payment method")
    is_primary: bool = Field(default=False, description="Whether this is the primary payment method")
    last_four_digits: Optional[str] = Field(None, description="Last four digits of card/account")
    expiration_month: Optional[int] = Field(None, description="Expiration month (1-12)")
    expiration_year: Optional[int] = Field(None, description="Expiration year (YYYY)")
    billing_name: Optional[str] = Field(None, description="Name on payment method")
    is_active: bool = Field(default=True, description="Whether payment method is active")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")

    def get_id(self) -> str:
        """Return the unique identifier for this payment method."""
        return self.id


class PaymentTransaction(BaseModel):
    """Payment transaction record model."""

    table_name: ClassVar[str] = "payment_transactions"

    id: str = Field(..., description="Unique identifier (TRAN-########)")
    billing_account_id: str = Field(..., description="Billing account identifier")
    payment_method_id: str = Field(..., description="Payment method identifier")
    amount: Decimal = Field(..., description="Transaction amount")
    payment_status: PaymentStatus = Field(..., description="Payment status")
    transaction_type: str = Field(..., description="Type of transaction")
    failure_reason: Optional[str] = Field(None, description="Reason for failure if applicable")
    processed_at: Optional[str] = Field(None, description="Processing timestamp")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")

    def get_id(self) -> str:
        """Return the unique identifier for this payment transaction."""
        return self.id
