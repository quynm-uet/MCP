"""List all logical tables available in AWS Data Warehouse.

Returns the set of tables (entities) supported by this connector. Used to discover 
available data containers for analytics and reporting.
"""

from typing import Type, List
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase


class GetTablesInput(BaseModel):
    """Input model for get_tables tool."""
    
    pass  # No input parameters required


class GetTablesOutput(BaseModel):
    """Output model for get_tables tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    tables: List[str] = Field(..., description="Array of table names")


class GetTables(Tool):
    """List all logical tables available in this AWS Data Warehouse connector."""
    
    @property
    def name(self) -> str:
        return "get_tables"
    
    @property
    def description(self) -> str:
        return "List all logical tables available in this AWS Data Warehouse connector"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTablesInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTablesOutput
    
    async def run(self, db: InMemoryDatabase, request: GetTablesInput) -> GetTablesOutput:
        """Execute the tool logic."""
        # Return available tables in AWS Data Warehouse
        return GetTablesOutput(
            tables=["ClientPerformance", "ClientFinancials"]
        )
