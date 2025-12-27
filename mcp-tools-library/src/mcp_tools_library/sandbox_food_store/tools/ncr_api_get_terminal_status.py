from typing import List, Optional, Type

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import POSTerminal


class GetTerminalStatusInput(BaseModel):
    """Input model for retrieving POS terminal status."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number to retrieve POS terminals for.",
        examples=["STR-00001234"],
    )

    terminal_id: Optional[str] = Field(
        None,
        description="Optional specific terminal ID to filter by.",
        examples=["POS-001"],
    )


class GetTerminalStatusOutput(BaseModel):
    """Output model containing POS terminal status records."""

    model_config = ConfigDict(extra="forbid")

    terminals: List[POSTerminal] = Field(
        ...,
        description=(
            "List of POS terminal records including status, "
            "software version, and peripheral device states."
        ),
    )


class GetTerminalStatusTool(Tool):
    """Retrieve POS terminal status for a store or a specific terminal."""

    @property
    def name(self) -> str:
        return "ncr_api_get_terminal_status"

    @property
    def summary(self) -> str:
        return "Get POS terminal status for a store."

    @property
    def description(self) -> str:
        return (
            "Retrieves status of all POS terminals at a store, or a specific terminal if terminal_id provided. "
            "Shows online/offline status and last transaction time."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTerminalStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTerminalStatusOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetTerminalStatusInput,
    ) -> GetTerminalStatusOutput:
        terminals = [
            t
            for t in db.get_all(POSTerminal)
            if t.store_number == request.store_number
        ]

        if request.terminal_id:
            terminals = [
                t for t in terminals if t.terminal_id == request.terminal_id
            ]

        if not terminals:
            raise Tool.ExecutionError(
                "Store or terminal not found"
            )

        return GetTerminalStatusOutput(terminals=terminals)
