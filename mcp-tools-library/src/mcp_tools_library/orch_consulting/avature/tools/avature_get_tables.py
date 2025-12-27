"""Get list of available tables in Avature ATS.

Returns list of available logical tables (entities) in the Avature connector for 
querying candidate, personal information, and job requisition data.
"""

from typing import List, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase


class AvatureGetTablesInput(BaseModel):
    """Input model for avature_get_tables tool."""
    pass  # No input parameters required


class AvatureGetTablesOutput(BaseModel):
    """Output model for avature_get_tables tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    tables: List[str] = Field(..., description="Array of table names")


class AvatureGetTables(Tool):
    """Get list of available tables in Avature ATS."""
    
    @property
    def name(self) -> str:
        return "get_tables"
    
    @property
    def description(self) -> str:
        return "Get list of available tables in Avature ATS"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AvatureGetTablesInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AvatureGetTablesOutput
    
    async def run(self, db: InMemoryDatabase, request: AvatureGetTablesInput) -> AvatureGetTablesOutput:
        """Execute the tool logic."""
        # Return the fixed list of available tables
        tables = ["Candidates", "CandidatePersonalInfo", "JobRequisitions"]
        
        return AvatureGetTablesOutput(tables=tables)