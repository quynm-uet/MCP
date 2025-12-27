from typing import List
from pydantic import BaseModel, Field

from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.jira.models import TableName


class GetTablesRequest(BaseModel):
    """Request model for get_tables (no input parameters)."""
    pass


class GetTablesResponse(BaseModel):
    """Response model for get_tables tool."""
    value: List[str] = Field(
        ...,
        description="Array of table names available in this Jira connector.",
        examples=[["Tickets", "Users"]],
    )


class GetTablesTool(Tool):
    """List all logical tables available in this Jira connector."""

    @property
    def name(self) -> str:
        return "get_tables"

    @property
    def description(self) -> str:
        return (
            "Returns the set of tables (entities) supported by this Jira connector "
            "(e.g., Tickets, Users). Use this to discover available data containers."
        )

    @property
    def request_model(self):
        return GetTablesRequest

    @property
    def output_model(self):
        return GetTablesResponse

    async def run(self, db: InMemoryDatabase, request=None) -> GetTablesResponse:
        """
        Return list of all logical tables (entities) registered in the Jira connector.
        These are returned from the TableName enum.
        """
        # Return all table names from the enum
        table_names = [table.value for table in TableName]

        return GetTablesResponse(value=table_names)
