"""Data models for Dataverse toolset.

Access control records for client contacts to bank systems and portals.
Managed via Microsoft Dataverse. Used for granting, tracking, and revoking 
access to CoreBanking portal, reporting systems, and document repositories.
"""

from enum import Enum
from typing import ClassVar, Optional
from pydantic import BaseModel, Field


class SystemEnum(str, Enum):
    """System/portal types for access control."""
    
    CORE_BANKING = "CoreBanking"
    REPORTING = "Reporting"
    DOCUMENT_PORTAL = "DocumentPortal"
    ALL = "All"


class AccessLevelEnum(str, Enum):
    """Level of access granted to users."""
    
    FULL = "Full"
    READ_ONLY = "ReadOnly"
    LIMITED = "Limited"


class AccessStatusEnum(str, Enum):
    """Current status of access record."""
    
    ACTIVE = "Active"
    REVOKED = "Revoked"
    SUSPENDED = "Suspended"
    PENDING = "Pending"


class ClientPortalAccess(BaseModel):
    """Access control record for client contact portal access.
    
    Tracks access grants and revocations for client contacts to various
    bank systems and portals. Maintains audit trail of access changes.
    """
    
    table_name: ClassVar[str] = "ClientPortalAccess"
    
    access_id: str = Field(
        ...,
        description="Unique identifier for the access record (GUID)."
    )
    client_employee_id: str = Field(
        ...,
        description="FK to Salesforce.ClientContacts.client_employee_id - the client contact who has access."
    )
    account_id: str = Field(
        ...,
        description="FK to Salesforce.Accounts - the client account this access is for."
    )
    contact_email: str = Field(
        ...,
        description="Email address used for portal login."
    )
    system: SystemEnum = Field(
        ...,
        description="System/portal this access is for."
    )
    access_level: AccessLevelEnum = Field(
        ...,
        description="Level of access granted."
    )
    status: AccessStatusEnum = Field(
        ...,
        description="Current status of access."
    )
    granted_by_employee_id: str = Field(
        ...,
        description="Bank employee who granted this access (FK to Salesforce.Employees)."
    )
    granted_at: str = Field(
        ...,
        description="Timestamp when access was granted (ISO-8601)."
    )
    revoked_by_employee_id: Optional[str] = Field(
        None,
        description="Bank employee who revoked this access (null if still active, FK to Salesforce.Employees)."
    )
    revoked_at: Optional[str] = Field(
        None,
        description="Timestamp when access was revoked (ISO-8601)."
    )
    revoked_reason: Optional[str] = Field(
        None,
        description="Reason for revocation (e.g., 'Employment terminated', 'Role change', 'Security concern')."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this access record."""
        return self.access_id


__all__ = [
    "SystemEnum",
    "AccessLevelEnum", 
    "AccessStatusEnum",
    "ClientPortalAccess",
]
