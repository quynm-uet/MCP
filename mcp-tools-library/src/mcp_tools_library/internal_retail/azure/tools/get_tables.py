"""Tool for listing all logical tables available in the Azure connector."""

from typing import Type

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, Field

from ..models import TableName


class GetTablesInput(BaseModel):
    """Input model for GetTables tool."""

    pass  # No input parameters required


class GetTablesOutput(BaseModel):
    """Output model for GetTables tool."""

    tables: list[str] = Field(
        ...,
        description="Array of table names (e.g., Users, Groups, Devices).",
        examples=[["Users", "MFAStatus", "Groups", "GroupMemberships", "Licenses", "Devices"]],
    )


class GetTablesTool(Tool):
    """Tool for listing all logical tables in Azure connector."""

    @property
    def name(self) -> str:
        return "get_tables"

    @property
    def description(self) -> str:
        return "List all logical tables available in this Azure connector."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTablesInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTablesOutput

    async def run(self, db: InMemoryDatabase, request: GetTablesInput) -> GetTablesOutput:
        """Execute the tool to list all available tables."""
        try:
            # Return the list of supported tables from the TableName enum
            tables = [table.value for table in TableName]
            return GetTablesOutput(tables=tables)
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to retrieve tables: {str(e)}")
