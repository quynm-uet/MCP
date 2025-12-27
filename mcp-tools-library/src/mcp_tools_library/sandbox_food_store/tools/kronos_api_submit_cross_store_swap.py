from datetime import datetime, timezone
from typing import Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import ShiftSwapRequest, ShiftSwapStatus, ApprovalStatus, Account, Employee


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class SubmitCrossStoreSwapInput(BaseModel):
    """Input model for submitting a cross-store shift swap."""

    model_config = ConfigDict(extra="forbid")

    requesting_employee_id: str = Field(
        ...,
        description="Employee initiating the swap.",
        examples=["EMP-00012345"],
    )
    target_employee_id: str = Field(
        ...,
        description="Employee accepting the swap.",
        examples=["EMP-00067890"],
    )
    requesting_store: str = Field(
        ...,
        description="Store of requesting employee.",
        examples=["STR-00001234"],
    )
    target_store: str = Field(
        ...,
        description="Store of target employee.",
        examples=["STR-00005678"],
    )
    original_shift_date: datetime = Field(
        ...,
        description="Original shift date.",
        examples=["2025-12-15"],
    )
    swap_shift_date: datetime = Field(
        ...,
        description="Shift date to swap to.",
        examples=["2025-12-16"],
    )


class SubmitCrossStoreSwapOutput(BaseModel):
    """Output model for shift swap submission."""

    model_config = ConfigDict(extra="forbid")

    swap_request_id: str = Field(
        ...,
        description="Generated swap request ID.",
        examples=["SWP-00001234"],
    )
    status: str = Field(
        ...,
        description="Initial status (always 'pending_dual_approval').",
        examples=["pending_dual_approval"],
    )
    requesting_store_approval: str = Field(
        ...,
        description="Approval status from requesting store SM.",
        examples=["pending"],
    )
    target_store_approval: str = Field(
        ...,
        description="Approval status from target store SM.",
        examples=["pending"],
    )


class SubmitCrossStoreSwapTool(Tool):
    """Submit a cross-store shift swap request."""

    @property
    def name(self) -> str:
        return "kronos_api_submit_cross_store_swap"

    @property
    def description(self) -> str:
        return (
            "Creates a shift swap request between two employees at different stores within the same district. "
            "Requires approval from both Store Managers before the swap is processed."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return SubmitCrossStoreSwapInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return SubmitCrossStoreSwapOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: SubmitCrossStoreSwapInput,
    ) -> SubmitCrossStoreSwapOutput:

        # Validate both employees exist
        requesting_employee = db.get_by_id(Employee, request.requesting_employee_id)
        target_employee = db.get_by_id(Employee, request.target_employee_id)
        
        if requesting_employee is None:
            raise Tool.ExecutionError(
                f"Employee not found: employee_id='{request.requesting_employee_id}'"
            )
        
        if target_employee is None:
            raise Tool.ExecutionError(
                f"Employee not found: employee_id='{request.target_employee_id}'"
            )

        # Validate both stores are in the same district
        all_accounts = db.get_all(Account)
        requesting_account = next(
            (a for a in all_accounts if a.account_number == request.requesting_store),
            None
        )
        target_account = next(
            (a for a in all_accounts if a.account_number == request.target_store),
            None
        )
        
        if requesting_account is None:
            raise Tool.ExecutionError(
                f"Store not found: store_number='{request.requesting_store}'"
            )
        
        if target_account is None:
            raise Tool.ExecutionError(
                f"Store not found: store_number='{request.target_store}'"
            )
        
        if requesting_account.district != target_account.district:
            raise Tool.ExecutionError(
                f"Stores are not in the same district. "
                f"Requesting store is in district '{requesting_account.district}', "
                f"target store is in district '{target_account.district}'."
            )

        existing = db.get_all(ShiftSwapRequest)
        next_index = len(existing) + 1

        swap_id = f"SWP-{next_index:08d}"
        now = FIXED_CURRENT_TIME

        swap = ShiftSwapRequest(
            id=swap_id,
            requesting_employee_id=request.requesting_employee_id,
            target_employee_id=request.target_employee_id,
            requesting_store=request.requesting_store,
            target_store=request.target_store,
            original_shift_date=request.original_shift_date,
            swap_shift_date=request.swap_shift_date,

            status=ShiftSwapStatus.PENDING,

            created_date=now,

            requesting_store_approval=ApprovalStatus.PENDING_STORE_MANAGER,
            target_store_approval=ApprovalStatus.PENDING_STORE_MANAGER,
        )

        db.create(swap)

        return SubmitCrossStoreSwapOutput(
            swap_request_id=swap_id,
            status="pending_dual_approval",
            requesting_store_approval=ApprovalStatus.PENDING_STORE_MANAGER,
            target_store_approval=ApprovalStatus.PENDING_STORE_MANAGER,
        )
