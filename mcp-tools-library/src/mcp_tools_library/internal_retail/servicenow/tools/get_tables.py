"""Tool for listing all logical tables available in ServiceNow connector."""

from typing import Type

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, Field


class GetTablesInput(BaseModel):
    """Input model for GetTables tool."""
    pass


class GetTablesOutput(BaseModel):
    """Output model for GetTables tool."""

    tables: list[str] = Field(
        description="Array of table names.",
        examples=[[
            "incident",
            "sn_customerservice_case",
            "sys_user",
            "core_company",
            "sys_user_group",
            "kb_knowledge",
            "label",
            "label_entry"
        ]]
    )


class GetTables(Tool):
    """Tool for listing all available tables in ServiceNow connector."""

    @property
    def name(self) -> str:
        return "get_tables"

    @property
    def description(self) -> str:
        return "List all logical tables available in this ServiceNow connector."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTablesInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTablesOutput

    async def run(self, db: InMemoryDatabase, request: GetTablesInput) -> GetTablesOutput:
        """Execute the tool to list all available tables."""
        tables = [
            "incident",
            "sn_customerservice_case",
            "sys_user",
            "core_company",
            "sys_user_group",
            "kb_knowledge",
            "label",
            "label_entry"
        ]
        
        return GetTablesOutput(tables=tables)
