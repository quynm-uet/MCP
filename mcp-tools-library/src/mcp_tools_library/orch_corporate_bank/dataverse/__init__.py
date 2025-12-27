"""Dataverse tools for client portal access management.

Access control records for client contacts to bank systems and portals.
Managed via Microsoft Dataverse. Used for granting, tracking, and revoking 
access to CoreBanking portal, reporting systems, and document repositories.
"""

from .tools import (
    GetTables,
    GetItem,
    GetItems,
    UpdateItem,
)
from .models import (
    ClientPortalAccess,
    SystemEnum,
    AccessLevelEnum,
    AccessStatusEnum,
)

__all__ = [
    "GetTables",
    "GetItem",
    "GetItems",
    "UpdateItem",
    "ClientPortalAccess",
    "SystemEnum",
    "AccessLevelEnum",
    "AccessStatusEnum",
]
