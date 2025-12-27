from typing import Type, Union

from pydantic import BaseModel, Field

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import ProjectCode, ClientContract, Item


class SapGetItemInput(BaseModel):
    table: str = Field(
        ...,
        description="Target table name: ProjectCodes or ClientContracts",
        examples=["ProjectCodes"],
    )
    id: str = Field(
        ...,
        description="Unique identifier of the record (project_code or contract_id)",
        examples=["PRJ-2025-001"],
    )


class SapGetItemOutput(BaseModel):

    item: Union[ProjectCode, ClientContract] = Field(..., description="The retrieved item from specified table")


class SapGetItemTool(Tool):

    @property
    def name(self) -> str:
        return "get_item"

    @property
    def description(self) -> str:
        return (
            "Reads one record from a specified SAP FI table by its unique ID. "
            "Use to get project code details (for time entry validation, expense allocation, "
            "access control) or client contract information (for relationship management, "
            "conflict checks). Read-only access."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return SapGetItemInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return SapGetItemOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: SapGetItemInput,
    ) -> SapGetItemOutput:

        if request.table == "ProjectCodes":
            items = db.get_all(ProjectCode)
            obj = next((p for p in items if p.project_code == request.id), None)

            if not obj:
                raise self.ExecutionError(
                    f"ProjectCode with id '{request.id}' not found."
                )

            return SapGetItemOutput(item=obj)

        if request.table == "ClientContracts":
            items = db.get_all(ClientContract)
            obj = next((c for c in items if c.contract_id == request.id), None)

            if not obj:
                raise self.ExecutionError(
                    f"ClientContract with id '{request.id}' not found."
                )

            return SapGetItemOutput(item=obj)

        raise self.ExecutionError(
            f"Table '{request.table}' is not supported. "
            "Supported tables: ProjectCodes, ClientContracts."
        )
