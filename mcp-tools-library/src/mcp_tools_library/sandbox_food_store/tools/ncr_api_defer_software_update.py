from typing import Type
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import POSSoftwareUpdate

# Fixed time for repeatability
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class DeferSoftwareUpdateInput(BaseModel):
    """Input model for deferring a pending POS software update."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number for which the software update should be deferred.",
        examples=["STR-00001234"],
    )

    defer_hours: int = Field(
        ...,
        description=(
            "Number of hours to defer the software update from the current scheduled time. "
            "Only applicable to optional updates."
        ),
        examples=[12],
    )


class DeferSoftwareUpdateOutput(BaseModel):
    """Output model for deferring software update."""

    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="Whether the deferral request was successful.",
        examples=[True],
    )

    new_scheduled_time: datetime | None = Field(
        default=None,
        description=(
            "New scheduled time for the software update if deferral succeeded. "
            "Absent if deferral was not applied."
        ),
        examples=["2025-09-18T14:00:00"],
    )

    reason: str | None = Field(
        default=None,
        description=(
            "Reason why the update could not be deferred. "
            "Possible values: 'mandatory_update', 'no_optional_updates'."
        ),
        examples=["mandatory_update"],
    )


class DeferSoftwareUpdateTool(Tool):

    @property
    def name(self) -> str:
        return "ncr_api_defer_software_update"

    @property
    def description(self) -> str:
        return (
            "Postpones a pending software update for a store's POS terminals. "
            "Only works for optional updates; mandatory security updates cannot be deferred."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return DeferSoftwareUpdateInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return DeferSoftwareUpdateOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: DeferSoftwareUpdateInput,
    ) -> DeferSoftwareUpdateOutput:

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

        if any(not u.can_defer for u in updates):
            return DeferSoftwareUpdateOutput(
                success=False,
                reason="mandatory_update",
            )

        deferable_update = next(
            (u for u in updates if u.can_defer),
            None,
        )

        if deferable_update is None:
            return DeferSoftwareUpdateOutput(
                success=False,
                reason="no_optional_updates",
            )

        new_time = FIXED_CURRENT_TIME + timedelta(hours=request.defer_hours)

        # Update scheduled_time as per specification
        deferable_update.scheduled_time = new_time
        deferable_update.status = "deferred"
        db.update(deferable_update)

        return DeferSoftwareUpdateOutput(
            success=True,
            new_scheduled_time=new_time,
        )
