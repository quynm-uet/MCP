from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import (
    POSTerminal,
    TerminalStatus,
)


class GetPeripheralStatusInput(BaseModel):
    """Input model for retrieving POS terminal peripheral status."""

    model_config = ConfigDict(extra="forbid")

    terminal_id: str = Field(
        ...,
        description="Unique POS terminal identifier.",
        examples=["POS-001"],
    )


class GetPeripheralStatusOutput(BaseModel):
    """Output model for POS terminal peripheral status."""

    model_config = ConfigDict(extra="forbid")

    card_reader_status: TerminalStatus = Field(
        ...,
        description="Card reader device status.",
        examples=[TerminalStatus.ONLINE],
    )
    receipt_printer_status: TerminalStatus = Field(
        ...,
        description="Receipt printer device status.",
        examples=[TerminalStatus.ONLINE],
    )
    scanner_status: TerminalStatus = Field(
        ...,
        description="Barcode scanner device status.",
        examples=[TerminalStatus.ONLINE],
    )


class GetPeripheralStatusTool(Tool):
    """Retrieves peripheral device status for a POS terminal."""

    @property
    def name(self) -> str:
        return "ncr_api_get_peripheral_status"

    @property
    def description(self) -> str:
        return (
            "Retrieves status of peripheral devices connected to a POS terminal "
            "including card reader, receipt printer, and barcode scanner."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetPeripheralStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetPeripheralStatusOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetPeripheralStatusInput,
    ) -> GetPeripheralStatusOutput:
        terminal = next(
            (
                t
                for t in db.get_all(POSTerminal)
                if t.terminal_id == request.terminal_id
            ),
            None,
        )

        if terminal is None:
            raise Tool.ExecutionError(
                f"Terminal {request.terminal_id} not found"
            )

        return GetPeripheralStatusOutput(
            card_reader_status=terminal.card_reader_status,
            receipt_printer_status=terminal.receipt_printer_status,
            scanner_status=terminal.scanner_status,
        )
