"""Models for Azure AD tools."""

from enum import Enum
from typing import List, Optional, ClassVar
from pydantic import BaseModel, Field


# Enums from database schema
class AccountStatus(str, Enum):
    """Account status values."""
    ACTIVE = "Active"
    DISABLED = "Disabled"
    SUSPENDED = "Suspended"


class MFAStatus(str, Enum):
    """MFA enrollment status values."""
    ENABLED = "Enabled"
    DISABLED = "Disabled"
    ENFORCED = "Enforced"
    NOT_REGISTERED = "Not Registered"


class PowerBILicense(str, Enum):
    """Power BI license status values."""
    ASSIGNED = "Assigned"
    NOT_ASSIGNED = "Not Assigned"
    EXPIRED = "Expired"


class LicenseStatus(str, Enum):
    """Overall license status values."""
    ACTIVE = "Active"
    EXPIRED = "Expired"
    PENDING = "Pending"
    REVOKED = "Revoked"


class DeviceStatus(str, Enum):
    """Device status values."""
    ACTIVE = "Active"
    DISABLED = "Disabled"
    PENDING_WIPE = "Pending Wipe"
    WIPED = "Wiped"
    LOST = "Lost"
    STOLEN = "Stolen"


class WipeCommand(str, Enum):
    """Remote wipe command status values."""
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    FAILED = "Failed"


# Database models
class TableList(BaseModel):
    """List of available tables in Azure AD connector."""
    
    tables: List[str] = Field(..., description="Array of table names")


class User(BaseModel):
    """Azure AD user account record with identity and licensing information."""
    
    table_name: ClassVar[str] = "users"
    
    user_id: str = Field(..., description="Unique Azure AD user identifier (ObjectID)")
    email: str = Field(..., description="User principal name (UPN) / email address")
    account_enabled: bool = Field(..., description="Whether account is enabled for sign-in")
    account_status: Optional[AccountStatus] = Field(None, description="Account status")
    mfa_status: Optional[MFAStatus] = Field(None, description="MFA enrollment status")
    last_signin: Optional[str] = Field(None, description="Last successful sign-in timestamp (ISO format)")
    powerbi_license: Optional[PowerBILicense] = Field(None, description="Power BI license status")
    license_status: Optional[LicenseStatus] = Field(None, description="Overall license status")
    usb_access_enabled: Optional[bool] = Field(None, description="Whether USB device access is enabled")
    
    def get_id(self) -> str:
        """Return the unique identifier for this user."""
        return self.user_id


class Device(BaseModel):
    """Managed device record for mobile device management."""
    
    table_name: ClassVar[str] = "devices"
    
    device_id: str = Field(..., description="Unique device identifier")
    status: DeviceStatus = Field(..., description="Device status")
    wipe_command: Optional[WipeCommand] = Field(None, description="Remote wipe command status")
    disabled_reason: Optional[str] = Field(None, description="Reason for device disablement")
    
    def get_id(self) -> str:
        """Return the unique identifier for this device."""
        return self.device_id


class GroupMembership(BaseModel):
    """Azure AD security group membership record for access control."""
    
    table_name: ClassVar[str] = "groupmemberships"
    
    group_id: str = Field(..., description="Azure AD group identifier (ObjectID)")
    group_name: str = Field(..., description="Human-readable group name")
    upn: str = Field(..., description="User principal name (email) of group member")
    added_at: Optional[str] = Field(None, description="Timestamp when added to group (ISO format)")
    added_by: Optional[str] = Field(None, description="Employee ID who granted membership")
    purpose: Optional[str] = Field(None, description="Purpose/justification for membership")
    expiration_date: Optional[str] = Field(None, description="Expiration date for temporary access (ISO format)")
    
    def get_id(self) -> str:
        """Return the unique composite identifier for this membership."""
        return f"{self.group_id}+{self.upn}"


__all__ = [
    "AccountStatus",
    "MFAStatus",
    "PowerBILicense",
    "LicenseStatus",
    "DeviceStatus",
    "WipeCommand",
    "TableList",
    "User",
    "Device",
    "GroupMembership",
]
