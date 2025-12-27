from typing import Type, Optional
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import EquipmentType
from mcp_tools_library.sandbox_food_store.models import (
    ReplacementCostPolicy,
)


class GetReplacementCostInput(BaseModel):
    """Input model for equipment replacement cost."""

    model_config = ConfigDict(extra="forbid")

    asset_type: EquipmentType = Field(
        ...,
        description="Type of equipment to be replaced.",
        examples=[EquipmentType.ESPRESSO_MACHINE],
    )
    model: Optional[str] = Field(
        None,
        description="Optional equipment model.",
        examples=["Mastrena II"],
    )


class GetReplacementCostOutput(BaseModel):
    """Output model for equipment replacement cost."""

    model_config = ConfigDict(extra="forbid")

    replacement_cost: Decimal = Field(
        ...,
        description="Equipment purchase cost.",
        examples=[Decimal("18000.00")],
    )
    installation_cost: Decimal = Field(
        ...,
        description="Installation labor cost.",
        examples=[Decimal("2700.00")],
    )
    total_cost: Decimal = Field(
        ...,
        description="Total replacement cost (equipment + installation).",
        examples=[Decimal("20700.00")],
    )
    lead_time_days: int = Field(
        ...,
        description="Days to procure and install.",
        ge=1,
        examples=[21],
    )


class GetReplacementCostTool(Tool):
    """Provides equipment replacement cost and lead time."""

    @property
    def name(self) -> str:
        return "cost_api_get_replacement_cost"

    @property
    def description(self) -> str:
        return (
            "Provides the replacement cost for equipment including purchase price, "
            "installation, and lead time for procurement."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetReplacementCostInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetReplacementCostOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetReplacementCostInput,
    ) -> GetReplacementCostOutput:

        policy = next(
            (
                p
                for p in db.get_all(ReplacementCostPolicy)
                if p.asset_type == request.asset_type
            ),
            None,
        )

        if policy is None:
            raise Tool.ExecutionError(
                f"No replacement cost data for asset type "
                f"{request.asset_type.value}"
            )

        installation_cost = (
            policy.replacement_cost * policy.installation_cost_pct
        ).quantize(Decimal("1.00"))

        total_cost = policy.replacement_cost + installation_cost

        return GetReplacementCostOutput(
            replacement_cost=policy.replacement_cost,
            installation_cost=installation_cost,
            total_cost=total_cost,
            lead_time_days=policy.lead_time_days,
        )
