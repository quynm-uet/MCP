"""Get list of available tables in Dataverse.

Returns a list of all tables available in the Microsoft Dataverse 
environment for client portal access management.
"""

from typing import List, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase


class GetTablesInput(BaseModel):
    """Input model for get_tables tool."""
    
    model_config = ConfigDict(extra='forbid')


class GetTablesOutput(BaseModel):
    """Output model for get_tables tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    tables: List[str] = Field(
        ...,
        description="List of available table names in Dataverse."
    )


class GetTables(Tool):
    """Tool for retrieving list of available Dataverse tables."""
    
    @property
    def name(self) -> str:
        return "get_tables"
    
    @property
    def description(self) -> str:
        return (
            "Returns a list of all tables available in the Microsoft Dataverse environment. "
            "Currently includes ClientPortalAccess table for managing client portal access "
            "control records. Use this to discover available tables before querying data."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTablesInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTablesOutput
    
    async def run(self, db: InMemoryDatabase, request: GetTablesInput) -> GetTablesOutput:
        """Return list of available tables."""
        tables = ["ClientPortalAccess"]
        return GetTablesOutput(tables=tables)
