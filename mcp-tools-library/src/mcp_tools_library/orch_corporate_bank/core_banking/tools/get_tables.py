"""
Tool for listing available tables in CoreBanking connector.
"""

from typing import List, Type
from pydantic import BaseModel, Field
from mcp_core import Tool
from mcp_core.db import InMemoryDatabase


class GetTablesInput(BaseModel):
    """Input model for get_tables tool (no parameters required)."""
    pass


class GetTablesOutput(BaseModel):
    """Output model for get_tables tool."""
    
    tables: List[str] = Field(
        ...,
        description="List of available table names in CoreBanking connector."
    )


class GetTablesTool(Tool):
    """List all logical tables available in CoreBanking connector."""
    
    @property
    def name(self) -> str:
        return "get_tables"
    
    @property
    def description(self) -> str:
        return (
            "List all logical tables available in this CoreBanking connector. "
            "Returns the set of tables (entities) supported by this connector "
            "(e.g., CreditFacilities, FacilityTransactions, PaymentTransactions, ClientPaymentTariffs). "
            "Use this to discover available data containers for credit and payment operations."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTablesInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTablesOutput
    
    async def run(self, db: InMemoryDatabase, request: GetTablesInput) -> GetTablesOutput:
        """Return list of available tables."""
        tables = [
            "CreditFacilities",
            "FacilityTransactions",
            "PaymentTransactions",
            "ClientPaymentTariffs"
        ]
        
        return GetTablesOutput(tables=tables)
