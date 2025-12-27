"""Salesforce CRM toolset for corporate banking.

Provides tools for managing accounts, contacts, employees, meetings, 
action items, and prospects in Salesforce CRM.
"""

from .models import (
    Account,
    ClientContact,
    Employee,
    ClientMeeting,
    ActionItem,
    Prospect,
)
from .tools import (
    GetTables,
    GetItem,
    GetItems,
    CreateItem,
    UpdateItem,
)

__all__ = [
    # Models
    "Account",
    "ClientContact",
    "Employee",
    "ClientMeeting",
    "ActionItem",
    "Prospect",
    # Tools
    "GetTables",
    "GetItem",
    "GetItems",
    "CreateItem",
    "UpdateItem",
]
