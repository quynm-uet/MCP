"""Tool for listing all logical tables available in Concur connector."""

from typing import Type

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, Field

from ..models import TableName


class GetTablesInput(BaseModel):
    """Input model for GetTables tool."""
    pass


class GetTablesOutput(BaseModel):
    """Output model for GetTables tool."""

    tables: list[str] = Field(
        description="Array of table names.",
        examples=[["Users", "TravelRequests", "CorporateCardTransactions", "CardTransactionDisputes", "ExpenseItems", "ExpenseReports", "ExpenseLines", "Receipts", "CostCenters", "Projects", "ReportExports"]]
    )


class GetTables(Tool):
    """Tool for listing all available tables in Concur connector."""

    @property
    def name(self) -> str:
        return "get_tables"

    @property
    def description(self) -> str:
        return "List all logical tables available in this Concur connector."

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
