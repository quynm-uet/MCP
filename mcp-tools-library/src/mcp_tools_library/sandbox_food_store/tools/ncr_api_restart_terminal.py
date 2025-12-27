from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import (
    POSTerminal,
    TerminalStatus,
)


class RestartTerminalInput(BaseModel):
    """Input model for restarting a POS terminal."""

    model_config = ConfigDict(extra="forbid")

    terminal_id: str = Field(
        ...,
        description="Unique POS terminal identifier.",
        examples=["POS-001"],
    )


class RestartTerminalOutput(BaseModel):
    """Output model for POS terminal restart."""

    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="Whether restart command was accepted.",
        examples=[True],
    )
    estimated_downtime_minutes: int = Field(
        ...,
        description="Estimated downtime during restart.",
        examples=[3],
    )


class RestartTerminalTool(Tool):
    """Initiates a soft restart of a POS terminal."""

    @property
    def name(self) -> str:
        return "ncr_api_restart_terminal"

    @property
    def description(self) -> str:
        return (
            "Initiates a soft restart of a POS terminal. "
            "Terminal will be unavailable for approximately 2-3 minutes during restart."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return RestartTerminalInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return RestartTerminalOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: RestartTerminalInput,
    ) -> RestartTerminalOutput:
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

        if terminal.status in {
            TerminalStatus.OFFLINE,
            TerminalStatus.MAINTENANCE,
        }:
            raise Tool.ExecutionError(
                "Terminal is already offline or in maintenance"
            )

        terminal.status = TerminalStatus.MAINTENANCE
        db.update(terminal)

        return RestartTerminalOutput(
            success=True,
            estimated_downtime_minutes=3,
        )
