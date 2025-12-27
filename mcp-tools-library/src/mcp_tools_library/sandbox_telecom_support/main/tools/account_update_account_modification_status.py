"""Tool implementation for updating account modification status."""

from datetime import datetime, timezone
from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import AccountModification, ModificationStatus


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class UpdateAccountModificationStatusInput(BaseModel):
    """Input for update_account_modification_status tool."""

    model_config = ConfigDict(extra="forbid")

    modification_id: str = Field(
        ...,
        description="Identifier of the account modification to update.",
        examples=["MOD-00000042"],
    )

    modification_status: ModificationStatus = Field(
        ...,
        description=(
            "New status to assign to the account modification. "
            "Valid transitions depend on the current status."
        ),
        examples=[ModificationStatus.APPROVED],
    )

    approved_by: Optional[str] = Field(
        None,
        description="Identifier of the agent or system approving the modification.",
        examples=["agent-12345"],
    )

    completed_at: Optional[str] = Field(
        None,
        description=(
            "Optional completion timestamp in ISO 8601 format. "
            "If not provided and status is set to Completed, the current time is used."
        ),
        examples=["2024-11-15T12:00:00Z"],
    )


class AccountModificationOutput(BaseModel):
    """Serialized account modification object."""

    model_config = ConfigDict(extra="forbid", use_enum_values=True)

    id: str
    billing_account_id: str
    customer_profile_id: str
    line_id: Optional[str] = None

    modification_type: str
    modification_status: ModificationStatus

    old_plan_id: Optional[str] = None
    new_plan_id: Optional[str] = None

    effective_date: Optional[str] = None
    prorated_amount: Optional[float] = None
    early_termination_fee: Optional[float] = None

    requires_approval: bool

    approved_by: Optional[str] = None
    approved_at: Optional[str] = None
    completed_at: Optional[str] = None

    created_at: str
    updated_at: str


class UpdateAccountModificationStatusOutput(BaseModel):
    """Output for update_account_modification_status tool."""

    model_config = ConfigDict(extra="forbid")

    modification: AccountModificationOutput = Field(
        ...,
        description=(
            "Updated account modification object with new status and timestamps."
        ),
    )


class UpdateAccountModificationStatusTool(Tool):
    """Tool implementation for updating account modification status."""

    @property
    def name(self) -> str:
        return "account_update_account_modification_status"

    @property
    def description(self) -> str:
        return (
            "Updates the status of an existing account modification, typically used to approve pending modifications, "
            "mark them as completed, or reject/cancel them. May update related service line or billing account records."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateAccountModificationStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateAccountModificationStatusOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: UpdateAccountModificationStatusInput,
    ) -> UpdateAccountModificationStatusOutput:
        """Update account modification status."""
        try:
            now = FIXED_CURRENT_TIME

            modification = db.get_by_id(
                AccountModification, request.modification_id
            )
            if not modification:
                raise Tool.ExecutionError(
                    f"Account modification not found: {request.modification_id}"
                )

            current_status = modification.modification_status
            new_status = request.modification_status

            valid_transitions = {
                ModificationStatus.PENDING: {
                    ModificationStatus.APPROVED,
                    ModificationStatus.REJECTED,
                    ModificationStatus.CANCELLED,
                },
                ModificationStatus.APPROVED: {
                    ModificationStatus.COMPLETED,
                    ModificationStatus.REJECTED,
                    ModificationStatus.CANCELLED,
                },
                ModificationStatus.COMPLETED: set(),
                ModificationStatus.REJECTED: set(),
                ModificationStatus.CANCELLED: set(),
            }

            if new_status not in valid_transitions.get(current_status, set()):
                raise Tool.ExecutionError(
                    f"Invalid status transition from "
                    f"{current_status.value} to {new_status.value}"
                )

            modification.modification_status = new_status

            if request.approved_by:
                modification.approved_by = request.approved_by

            if new_status == ModificationStatus.APPROVED:
                modification.approved_at = now

            if request.completed_at:
                modification.completed_at = datetime.fromisoformat(
                    request.completed_at.replace("Z", "+00:00")
                )
            elif new_status == ModificationStatus.COMPLETED:
                modification.completed_at = now

            modification.updated_at = now
            db.update(modification)

            modification_output = AccountModificationOutput(
                id=modification.id,
                billing_account_id=modification.billing_account_id,
                customer_profile_id=modification.customer_profile_id,
                line_id=modification.line_id,
                modification_type=modification.modification_type,
                modification_status=modification.modification_status,
                old_plan_id=modification.old_plan_id,
                new_plan_id=modification.new_plan_id,
                effective_date=(
                    modification.effective_date.isoformat()
                    if modification.effective_date
                    else None
                ),
                prorated_amount=modification.prorated_amount,
                early_termination_fee=modification.early_termination_fee,
                requires_approval=modification.requires_approval,
                approved_by=modification.approved_by,
                approved_at=(
                    modification.approved_at.isoformat()
                    if modification.approved_at
                    else None
                ),
                completed_at=(
                    modification.completed_at.isoformat()
                    if modification.completed_at
                    else None
                ),
                created_at=modification.created_at.isoformat(),
                updated_at=modification.updated_at.isoformat(),
            )

            return UpdateAccountModificationStatusOutput(
                modification=modification_output
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(
                f"Failed to update account modification status: {str(e)}"
            )
