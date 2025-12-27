from typing import Type, List
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import (
    POSTerminal,
    TerminalStatus,
)


class GetTerminalDiagnosticsInput(BaseModel):
    """Input model for retrieving POS terminal diagnostics."""

    model_config = ConfigDict(extra="forbid")

    terminal_id: str = Field(
        ...,
        description="Unique POS terminal identifier.",
        examples=["POS-001"],
    )


class TerminalDiagnostics(BaseModel):
    """Diagnostic payload returned by NCR diagnostics API (simulated)."""

    model_config = ConfigDict(extra="forbid")

    terminal_id: str = Field(
        ...,
        description="Terminal identifier.",
        examples=["POS-001"],
    )
    status: TerminalStatus = Field(
        ...,
        description="Overall terminal status.",
        examples=[TerminalStatus.ONLINE],
    )
    software_version: str = Field(
        ...,
        description="Installed POS software version.",
        examples=["v12.4.1"],
    )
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
    error_codes: List[str] = Field(
        default_factory=list,
        description="Simulated NCR diagnostic error codes (not persisted in DB).",
        examples=[[]],
    )


class GetTerminalDiagnosticsOutput(BaseModel):
    """Output model for POS terminal diagnostics."""

    model_config = ConfigDict(extra="forbid")

    diagnostics: TerminalDiagnostics = Field(
        ...,
        description="Diagnostic data for the specified terminal.",
    )


class GetTerminalDiagnosticsTool(Tool):
    """Retrieves diagnostic information for a POS terminal."""

    @property
    def name(self) -> str:
        return "ncr_api_get_terminal_diagnostics"

    @property
    def description(self) -> str:
        return (
            "Retrieves detailed diagnostic data for a specific POS terminal including hardware component status, software version, and any error logs."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTerminalDiagnosticsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTerminalDiagnosticsOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetTerminalDiagnosticsInput,
    ) -> GetTerminalDiagnosticsOutput:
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

        diagnostics = TerminalDiagnostics(
            terminal_id=terminal.terminal_id,
            status=terminal.status,
            software_version=terminal.software_version,
            card_reader_status=terminal.card_reader_status,
            receipt_printer_status=terminal.receipt_printer_status,
            scanner_status=terminal.scanner_status,
            error_codes=[],
        )

        return GetTerminalDiagnosticsOutput(diagnostics=diagnostics)
