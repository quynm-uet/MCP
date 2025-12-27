"""Tool implementation for retrieving account modifications."""

from datetime import datetime
from typing import List, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import AccountModification, ModificationStatus


class GetAccountModificationsInput(BaseModel):
    """Input for get_account_modifications tool."""

    model_config = ConfigDict(extra="forbid")

    billing_account_id: Optional[str] = Field(
        None,
        description="Billing account identifier used to retrieve modification history.",
        examples=["BILL-12345678"],
    )

    customer_profile_id: Optional[str] = Field(
        None,
        description="Customer profile identifier used to retrieve modification history.",
        examples=["CUST-12345678"],
    )

    line_id: Optional[str] = Field(
        None,
        description="Service line identifier used to retrieve modification history.",
        examples=["LINE-12345678"],
    )

    modification_type: Optional[str] = Field(
        None,
        description="Filter modifications by type (e.g., 'Plan Change', 'Service Cancellation').",
        examples=["Plan Change"],
    )

    start_date: Optional[str] = Field(
        None,
        description="ISO 8601 start date for filtering modifications by creation timestamp.",
        examples=["2024-01-01T00:00:00Z"],
    )

    end_date: Optional[str] = Field(
        None,
        description="ISO 8601 end date for filtering modifications by creation timestamp.",
        examples=["2024-12-31T23:59:59Z"],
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


class GetAccountModificationsOutput(BaseModel):
    """Output for get_account_modifications tool."""

    model_config = ConfigDict(extra="forbid")

    modifications: List[AccountModificationOutput] = Field(
        ...,
        description=(
            "Array of account modification records matching the provided filters. "
            "Array may be empty if no modifications are found."
        ),
    )


class GetAccountModificationsTool(Tool):
    """Tool implementation for retrieving account modifications."""

    @property
    def name(self) -> str:
        return "account_get_account_modifications"

    @property
    def description(self) -> str:
        return (
            "Fetches account modification records showing plan changes, service cancellations, and other account modifications. "
            "Can be filtered by date range, modification type, line ID, or status. "
            "Returns detailed modification history including old and new plan IDs, effective dates, prorated amounts, and early termination fees."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetAccountModificationsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetAccountModificationsOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetAccountModificationsInput,
    ) -> GetAccountModificationsOutput:
        """Retrieve account modifications by filters."""
        try:
            all_modifications = db.get_all(AccountModification)

            start_date = (
                datetime.fromisoformat(request.start_date.replace("Z", "+00:00"))
                if request.start_date
                else None
            )
            end_date = (
                datetime.fromisoformat(request.end_date.replace("Z", "+00:00"))
                if request.end_date
                else None
            )

            filtered: List[AccountModification] = []

            for modification in all_modifications:
                if request.billing_account_id:
                    if modification.billing_account_id != request.billing_account_id:
                        continue
                elif request.customer_profile_id:
                    if modification.customer_profile_id != request.customer_profile_id:
                        continue
                elif request.line_id:
                    if modification.line_id != request.line_id:
                        continue

                if request.modification_type:
                    if modification.modification_type != request.modification_type:
                        continue

                if start_date and modification.created_at < start_date:
                    continue

                if end_date and modification.created_at > end_date:
                    continue

                filtered.append(modification)

            filtered.sort(key=lambda m: m.created_at, reverse=True)

            output = [
                AccountModificationOutput(
                    id=m.id,
                    billing_account_id=m.billing_account_id,
                    customer_profile_id=m.customer_profile_id,
                    line_id=m.line_id,
                    modification_type=m.modification_type,
                    modification_status=m.modification_status,
                    old_plan_id=m.old_plan_id,
                    new_plan_id=m.new_plan_id,
                    effective_date=(
                        m.effective_date.isoformat()
                        if m.effective_date
                        else None
                    ),
                    prorated_amount=m.prorated_amount,
                    early_termination_fee=m.early_termination_fee,
                    requires_approval=m.requires_approval,
                    approved_by=m.approved_by,
                    approved_at=(
                        m.approved_at.isoformat()
                        if m.approved_at
                        else None
                    ),
                    completed_at=(
                        m.completed_at.isoformat()
                        if m.completed_at
                        else None
                    ),
                    created_at=m.created_at.isoformat(),
                    updated_at=m.updated_at.isoformat(),
                )
                for m in filtered
            ]

            return GetAccountModificationsOutput(modifications=output)

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(
                f"Failed to retrieve account modifications: {str(e)}"
            )
