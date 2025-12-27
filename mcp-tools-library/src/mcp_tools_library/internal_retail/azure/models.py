"""Azure specific Pydantic models."""

import enum
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field, ConfigDict


class TableName(str, enum.Enum):
    """Enum of valid table names in Azure."""

    USERS = "Users"
    MFA_STATUS = "MFAStatus"
    GROUPS = "Groups"
    GROUP_MEMBERSHIPS = "GroupMemberships"
    LICENSES = "Licenses"
    DEVICES = "Devices"


class DeviceStatusEnum(str, enum.Enum):
    """Enum of valid device status values."""

    ASSIGNED = "Assigned"
    ACTIVE = "Active"
    RMA = "RMA"


class DeviceStateEnum(str, enum.Enum):
    """Enum of valid device state values."""

    STAGED = "staged"


class User(BaseModel):
    """User entity model."""

    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(..., description="Unique directory user identifier.")
    email: str = Field(..., description="User's primary work email.")
    title: Optional[str] = Field(None, description="User's job title.")
    department: Optional[str] = Field(None, description="User's department.")
    is_guest: Optional[bool] = Field(None, description="Indicates if the user is a guest account.")
    teams_id: Optional[str] = Field(None, description="Teams chat identifier for direct messaging.")
    mailbox_id: Optional[str] = Field(None, description="Mailbox identifier for calendar/email operations.")

    def get_id(self) -> str:
        """Return the ID of this user."""
        return self.user_id


class Mfastatu(BaseModel):
    """MFA status entity model."""

    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(..., description="Foreign key to Users.user_id.")
    methods: Optional[List[str]] = Field(None, description="Array of configured MFA methods.")
    reset_required: Optional[bool] = Field(None, description="Flag indicating a reset has been initiated.")

    def get_id(self) -> str:
        """Return the ID of this MFA status."""
        return self.user_id


class Group(BaseModel):
    """Group entity model."""

    model_config = ConfigDict(extra="forbid")

    group_id: str = Field(..., description="Unique group identifier.")
    name: str = Field(..., description="Display name of the group.")

    def get_id(self) -> str:
        """Return the ID of this group."""
        return self.group_id


class GroupMembership(BaseModel):
    """Group membership entity model."""

    model_config = ConfigDict(extra="forbid")

    group_id: str = Field(..., description="Group identifier.")
    user_id: str = Field(..., description="User identifier.")

    def get_id(self) -> str:
        """Return the composite ID of this group membership."""
        return f"{self.group_id}|{self.user_id}"


class License(BaseModel):
    """License entity model."""

    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(..., description="User identifier.")
    license_sku_ids: Optional[List[str]] = Field(None, description="Array of assigned license SKU identifiers.")

    def get_id(self) -> str:
        """Return the ID of this license."""
        # Spec says primary_key is null, but we need a unique identifier for database operations
        # Using user_id as the ID since typically one user has one license record
        return self.user_id


class Device(BaseModel):
    """Device entity model."""

    model_config = ConfigDict(extra="forbid")

    device_id: str = Field(..., description="Unique device identifier.")
    serial: Optional[str] = Field(None, description="Hardware serial number.")
    state: Optional[DeviceStateEnum] = Field(None, description="Device provisioning state.")
    status: Optional[DeviceStatusEnum] = Field(None, description="Operational status.")
    assigned_to_user_id: Optional[str] = Field(None, description="User currently assigned to the device.")
    mdm_retire: Optional[bool] = Field(None, description="Flag to trigger MDM retire/deprovision.")
    accountEnabled: Optional[bool] = Field(None, description="Whether the device account is enabled in IdP.")

    def get_id(self) -> str:
        """Return the ID of this device."""
        return self.device_id




class TableList(BaseModel):
    """List of available logical tables."""

    model_config = ConfigDict(extra="forbid")

    tables: List[str] = Field(..., description="Array of table names.")


class Item(BaseModel):
    """Generic item record returned from an Azure table."""

    model_config = ConfigDict(extra="allow")

    # This model accepts any fields dynamically
    pass


# === CREATE INPUT MODELS ===

class UserCreateInput(BaseModel):
    """Input schema for creating a user."""
    user_id: str = Field(..., description="Unique directory user identifier.", examples=["USER-00123"])
    email: str = Field(..., description="User's primary work email.", examples=["user@example.com"])
    title: Optional[str] = Field(None, description="User's job title.", examples=["Software Engineer"])
    department: Optional[str] = Field(None, description="User's department.", examples=["Engineering"])
    is_guest: Optional[bool] = Field(None, description="Indicates if the user is a guest account.", examples=[False])
    teams_id: Optional[str] = Field(None, description="Teams chat identifier for direct messaging.", examples=["19:meeting_abc123"])
    mailbox_id: Optional[str] = Field(None, description="Mailbox identifier for calendar/email operations.", examples=["mailbox-123"])


class MfastatuCreateInput(BaseModel):
    """Input schema for creating an MFA status."""
    user_id: str = Field(..., description="Foreign key to Users.user_id.", examples=["USER-00123"])
    methods: Optional[List[str]] = Field(None, description="Array of configured MFA methods.", examples=[["authenticator_app", "sms"]])
    reset_required: Optional[bool] = Field(None, description="Flag indicating a reset has been initiated.", examples=[False])


class GroupCreateInput(BaseModel):
    """Input schema for creating a group."""
    group_id: str = Field(..., description="Unique group identifier.", examples=["GRP-0001"])
    name: str = Field(..., description="Display name of the group.", examples=["Engineering Team"])


class GroupMembershipCreateInput(BaseModel):
    """Input schema for creating a group membership."""
    group_id: str = Field(..., description="Group identifier.", examples=["GRP-0001"])
    user_id: str = Field(..., description="User identifier.", examples=["USER-00123"])


class LicenseCreateInput(BaseModel):
    """Input schema for creating a license."""
    user_id: str = Field(..., description="User identifier.", examples=["USER-00123"])
    license_sku_ids: Optional[List[str]] = Field(None, description="Array of assigned license SKU identifiers.", examples=[["E3", "P1"]])


class DeviceCreateInput(BaseModel):
    """Input schema for creating a device."""
    device_id: str = Field(..., description="Unique device identifier.", examples=["DEV-0001"])
    serial: Optional[str] = Field(None, description="Hardware serial number.", examples=["SN-123456"])
    state: Optional[DeviceStateEnum] = Field(None, description="Device provisioning state.", examples=["staged"])
    status: Optional[DeviceStatusEnum] = Field(None, description="Operational status.", examples=["Assigned"])
    assigned_to_user_id: Optional[str] = Field(None, description="User currently assigned to the device.", examples=["USER-00123"])
    mdm_retire: Optional[bool] = Field(None, description="Flag to trigger MDM retire/deprovision.", examples=[False])
    accountEnabled: Optional[bool] = Field(None, description="Whether the device account is enabled in IdP.", examples=[True])


# === UPDATE INPUT MODELS ===

class UserUpdateInput(BaseModel):
    """Input schema for updating a user."""
    email: Optional[str] = Field(None, description="User's primary work email.", examples=["user@example.com"])
    title: Optional[str] = Field(None, description="User's job title.", examples=["Senior Software Engineer"])
    department: Optional[str] = Field(None, description="User's department.", examples=["Engineering"])
    is_guest: Optional[bool] = Field(None, description="Indicates if the user is a guest account.", examples=[False])
    teams_id: Optional[str] = Field(None, description="Teams chat identifier for direct messaging.", examples=["19:meeting_abc123"])
    mailbox_id: Optional[str] = Field(None, description="Mailbox identifier for calendar/email operations.", examples=["mailbox-123"])


class MfastatuUpdateInput(BaseModel):
    """Input schema for updating an MFA status."""
    methods: Optional[List[str]] = Field(None, description="Array of configured MFA methods.", examples=[[], ["authenticator_app"]])
    reset_required: Optional[bool] = Field(None, description="Flag indicating a reset has been initiated.", examples=[True])


class GroupUpdateInput(BaseModel):
    """Input schema for updating a group."""
    name: Optional[str] = Field(None, description="Display name of the group.", examples=["Updated Engineering Team"])


class GroupMembershipUpdateInput(BaseModel):
    """Input schema for updating a group membership."""
    # GroupMembership has composite key, so no updatable fields
    # This model exists for consistency but should not have any fields
    pass


class LicenseUpdateInput(BaseModel):
    """Input schema for updating a license."""
    license_sku_ids: Optional[List[str]] = Field(None, description="Array of assigned license SKU identifiers.", examples=[["E3", "P1"]])


class DeviceUpdateInput(BaseModel):
    """Input schema for updating a device."""
    serial: Optional[str] = Field(None, description="Hardware serial number.", examples=["SN-123456"])
    state: Optional[DeviceStateEnum] = Field(None, description="Device provisioning state.", examples=["staged"])
    status: Optional[DeviceStatusEnum] = Field(None, description="Operational status.", examples=["RMA"])
    assigned_to_user_id: Optional[str] = Field(None, description="User currently assigned to the device.", examples=["USER-00123"])
    mdm_retire: Optional[bool] = Field(None, description="Flag to trigger MDM retire/deprovision.", examples=[True])
    accountEnabled: Optional[bool] = Field(None, description="Whether the device account is enabled in IdP.", examples=[False])


# === FILTER MODELS FOR UPDATE ===

class UserFilter(BaseModel):
    """Filter model for identifying a user."""
    user_id: str = Field(..., description="User ID.", examples=["USER-00123"])


class MfastatuFilter(BaseModel):
    """Filter model for identifying an MFA status."""
    user_id: str = Field(..., description="User ID.", examples=["USER-00123"])


class GroupFilter(BaseModel):
    """Filter model for identifying a group."""
    group_id: Optional[str] = Field(None, description="Group ID.", examples=["GRP-0001"])
    name: Optional[str] = Field(None, description="Group name.", examples=["Engineering Team"])


class GroupMembershipFilter(BaseModel):
    """Filter model for identifying a group membership."""
    group_id: Optional[str] = Field(None, description="Group ID.", examples=["GRP-0001"])
    user_id: Optional[str] = Field(None, description="User ID.", examples=["USER-00123"])


class LicenseFilter(BaseModel):
    """Filter model for identifying a license."""
    user_id: str = Field(..., description="User ID.", examples=["USER-00123"])


class DeviceFilter(BaseModel):
    """Filter model for identifying a device."""
    device_id: str = Field(..., description="Device ID.", examples=["DEV-0001"])
