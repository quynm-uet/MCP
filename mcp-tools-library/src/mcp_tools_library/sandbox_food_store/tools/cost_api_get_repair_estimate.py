from typing import Type, Optional, List
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import EquipmentType
from mcp_tools_library.sandbox_food_store.models import (
    RepairCostPolicy,
)


class GetRepairEstimateInput(BaseModel):
    """Input model for repair cost estimation."""

    model_config = ConfigDict(extra="forbid")

    asset_type: EquipmentType = Field(
        ...,
        description="Type of equipment requiring repair.",
        examples=[EquipmentType.ESPRESSO_MACHINE],
    )
    problem_category: str = Field(
        ...,
        description="Problem category describing the issue.",
        examples=["grinder_blockage"],
    )
    vendor_id: Optional[str] = Field(
        None,
        description="Optional vendor identifier.",
        examples=["VND-00012345"],
    )


class GetRepairEstimateOutput(BaseModel):
    """Output model for repair cost estimation."""

    model_config = ConfigDict(extra="forbid")

    estimated_cost_min: Decimal = Field(
        ...,
        description="Minimum estimated repair cost.",
        examples=[Decimal("200.00")],
    )
    estimated_cost_max: Decimal = Field(
        ...,
        description="Maximum estimated repair cost.",
        examples=[Decimal("800.00")],
    )
    typical_parts: Optional[List[str]] = Field(
        None,
        description="Typical parts needed for this repair.",
    )
    labor_hours: int = Field(
        ...,
        description="Estimated labor hours.",
        ge=1,
        examples=[2],
    )


class GetRepairEstimateTool(Tool):
    """Provides estimated repair cost range based on asset type."""

    @property
    def name(self) -> str:
        return "cost_api_get_repair_estimate"

    @property
    def description(self) -> str:
        return (
            "Provides estimated repair cost range based on asset type, problem category, and historical data. "
            "Used for approval threshold determination"
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetRepairEstimateInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetRepairEstimateOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetRepairEstimateInput,
    ) -> GetRepairEstimateOutput:

        policy = next(
            (
                p
                for p in db.get_all(RepairCostPolicy)
                if p.asset_type == request.asset_type
            ),
            None,
        )

        if policy is None:
            raise Tool.ExecutionError(
                f"No repair estimate available for asset type "
                f"{request.asset_type.value}"
            )

        return GetRepairEstimateOutput(
            estimated_cost_min=policy.estimated_cost_min,
            estimated_cost_max=policy.estimated_cost_max,
            typical_parts=policy.typical_parts or None,
            labor_hours=policy.labor_hours,
        )
