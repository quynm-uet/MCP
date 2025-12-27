"""Tool for retrieving available Azure AD tables."""

from typing import Type

from pydantic import BaseModel

from mcp_core import Tool, InMemoryDatabase
from ..models import TableList


class AzureadGetTablesInput(BaseModel):
    """Input schema for azuread_get_tables - no parameters required."""
    pass


class AzureadGetTables(Tool):
    """Get list of available tables in Azure AD connector."""
    
    @property
    def name(self) -> str:
        return "get_tables"
    
    @property
    def description(self) -> str:
        return "Get list of available Azure AD tables (Users, Devices, GroupMemberships)"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AzureadGetTablesInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return TableList
    
    async def run(self, db: InMemoryDatabase, request: AzureadGetTablesInput) -> TableList:
        """Execute the tool to get available tables."""
        tables = ["Users", "Devices", "GroupMemberships"]
        return TableList(tables=tables)
