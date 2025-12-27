"""Tool implementation for retrieving available plans."""

from decimal import Decimal
from typing import List, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import Plan, MobilePlanType, ServiceType


class GetAvailablePlansInput(BaseModel):
    """Input for get_available_plans tool."""

    model_config = ConfigDict(
        extra="forbid",
        use_enum_values=True,
    )

    service_type: Optional[ServiceType] = Field(
        None,
        description=(
            "Type of service for which plans should be retrieved. "
            "Used to filter plans by service category."
        ),
        examples=[ServiceType.mobile.value],
    )

    mobile_plan_type: Optional[MobilePlanType] = Field(
        None,
        description=(
            "Mobile plan category used to filter available mobile plans. "
            "Ignored for non-mobile service types."
        ),
        examples=[MobilePlanType.INDIVIDUAL_PLAN.value],
    )

    is_active: Optional[bool] = Field(
        None,
        description=(
            "Whether to return only currently active plans. "
            "If omitted, both active and inactive plans may be returned."
        ),
        examples=[True],
    )


class PlanOutput(BaseModel):
    """Serialized service plan object."""

    model_config = ConfigDict(
        extra="forbid",
        use_enum_values=True,
    )

    id: str = Field(
        ...,
        description="Unique identifier of the service plan.",
        examples=["PLAN-00000001"],
    )

    plan_name: str = Field(
        ...,
        description="Human-readable name of the service plan.",
        examples=["Mobile Premium Individual"],
    )

    service_type: str = Field(
        ...,
        description="Type of service provided by the plan.",
        examples=["Mobile Service"],
    )

    mobile_plan_type: Optional[str] = Field(
        None,
        description="Mobile plan category, if applicable.",
        examples=["Individual Plan"],
    )

    mobile_plan_tier: Optional[str] = Field(
        None,
        description="Tier level of the mobile plan.",
        examples=["Premium (unlimited data)"],
    )

    home_internet_speed_tier: Optional[str] = Field(
        None,
        description="Speed tier for home internet plans.",
        examples=["Gigabit (1000+ Mbps)"],
    )

    monthly_price: Decimal = Field(
        ...,
        description="Monthly subscription price in USD.",
        examples=[99.99],
    )

    data_limit_gb: Optional[int] = Field(
        None,
        description="Monthly data limit in gigabytes, if applicable.",
        examples=[50],
    )

    is_unlimited_data: bool = Field(
        ...,
        description="Whether the plan includes unlimited data.",
        examples=[True],
    )

    contract_term: Optional[str] = Field(
        None,
        description="Contract duration associated with the plan.",
        examples=["24-Month Contract"],
    )

    is_promotional: bool = Field(
        ...,
        description="Whether the plan is currently promotional.",
        examples=[False],
    )

    promotional_price: Optional[float] = Field(
        None,
        description="Discounted promotional price, if applicable.",
        examples=[69.99],
    )

    promotion_end_date: Optional[str] = Field(
        None,
        description="ISO 8601 timestamp when the promotion ends.",
        examples=["2024-12-31T23:59:59Z"],
    )


class GetAvailablePlansOutput(BaseModel):
    """Output for get_available_plans tool."""

    model_config = ConfigDict(
        extra="forbid",
    )

    plans: List[PlanOutput] = Field(
        ...,
        description="List of available service plans matching the provided filters.",
    )


class GetAvailablePlansTool(Tool):
    """Tool implementation for retrieving available plans."""

    @property
    def name(self) -> str:
        return "account_get_available_plans"

    @property
    def description(self) -> str:
        return (
            "Retrieve available service plans filtered by service type and other criteria. "
            "Fetches available service plans from the plan catalog, optionally filtered by service type, "
            "mobile plan type, or active status. Returns plan details including pricing, features, and contract terms."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetAvailablePlansInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetAvailablePlansOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetAvailablePlansInput,
    ) -> GetAvailablePlansOutput:
        try:
            all_plans = db.get_all(Plan)

            filtered_plans: list[Plan] = []
            for plan in all_plans:
                if request.service_type:
                    if plan.service_type.value != request.service_type:
                        continue

                if request.mobile_plan_type:
                    if not plan.mobile_plan_type or plan.mobile_plan_type.value != request.mobile_plan_type:
                        continue

                if request.is_active is not None:
                    if plan.is_active != request.is_active:
                        continue

                filtered_plans.append(plan)

            filtered_plans.sort(key=lambda p: p.monthly_price)

            plans_output = [
                PlanOutput(
                    id=plan.id,
                    plan_name=plan.plan_name,
                    service_type=plan.service_type.value,
                    mobile_plan_type=(
                        plan.mobile_plan_type.value
                        if plan.mobile_plan_type else None
                    ),
                    mobile_plan_tier=(
                        plan.mobile_plan_tier.value
                        if plan.mobile_plan_tier else None
                    ),
                    home_internet_speed_tier=(
                        plan.home_internet_speed_tier.value
                        if plan.home_internet_speed_tier else None
                    ),
                    monthly_price=plan.monthly_price,
                    data_limit_gb=plan.data_limit_gb,
                    is_unlimited_data=plan.is_unlimited_data,
                    contract_term=(
                        plan.contract_term.value
                        if plan.contract_term else None
                    ),
                    is_promotional=plan.is_promotional,
                    promotional_price=plan.promotional_price,
                    promotion_end_date=(
                        plan.promotion_end_date.isoformat()
                        if plan.promotion_end_date else None
                    ),
                )
                for plan in filtered_plans
            ]

            return GetAvailablePlansOutput(plans=plans_output)

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(
                f"Failed to retrieve available plans: {str(e)}"
            )
