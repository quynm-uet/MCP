from datetime import datetime
from typing import Type, List
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import POSSoftwareUpdate


class GetSoftwareUpdateStatusInput(BaseModel):
    """Input model for software update status lookup."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"],
    )


class SoftwareUpdateInfo(BaseModel):
    """Information about a pending POS software update for a terminal."""

    model_config = ConfigDict(extra="forbid")

    terminal_id: str = Field(
        ...,
        description="POS terminal identifier with a pending software update.",
        examples=["POS-001"],
    )

    update_version: str = Field(
        ...,
        description="Version number of the software update.",
        examples=["15.4.0"],
    )

    update_type: str = Field(
        ...,
        description=(
            "Type of software update. "
            "'mandatory' indicates a required security update; "
            "'optional' indicates a feature update that may be deferred."
        ),
        examples=["mandatory", "optional"],
    )

    can_defer: bool = Field(
        ...,
        description=(
            "Indicates whether the update can be deferred. "
            "False for mandatory security updates."
        ),
        examples=[True],
    )

    defer_until: datetime | None = Field(
        None,
        description=(
            "Datetime until which the update has been deferred. "
            "Null if the update has not been deferred."
        ),
        examples=["2025-09-22T03:00:00"],
    )

    estimated_downtime_minutes: int = Field(
        ...,
        description="Estimated terminal downtime in minutes during the update.",
        examples=[3],
    )


class GetSoftwareUpdateStatusOutput(BaseModel):
    """Output model for software update status."""

    model_config = ConfigDict(extra="forbid")

    pending_updates: List[SoftwareUpdateInfo]


class GetSoftwareUpdateStatusTool(Tool):

    @property
    def name(self) -> str:
        return "ncr_api_get_software_update_status"

    @property
    def description(self) -> str:
        return (
            "Retrieves information about pending software updates for POS terminals at a store, "
            "including update type (mandatory security vs optional feature) and whether updates can be deferred."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetSoftwareUpdateStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetSoftwareUpdateStatusOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetSoftwareUpdateStatusInput,
    ) -> GetSoftwareUpdateStatusOutput:
        updates = [
            u
            for u in db.get_all(POSSoftwareUpdate)
            if u.store_number == request.store_number
            and u.status == "pending"
        ]

        if not updates:
            raise Tool.ExecutionError(
                "Store not found or no pending updates"
            )

        return GetSoftwareUpdateStatusOutput(
            pending_updates=[
                SoftwareUpdateInfo(
                    terminal_id=u.terminal_id,
                    update_version=u.update_version,
                    update_type=u.update_type,
                    can_defer=u.can_defer,
                    defer_until=u.defer_until,
                    estimated_downtime_minutes=u.estimated_downtime_minutes,
                )
                for u in updates
            ]
        )
