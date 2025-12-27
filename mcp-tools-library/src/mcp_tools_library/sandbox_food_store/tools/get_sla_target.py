from typing import Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import CasePriority, StoreTier, SlaTier


SLA_TIER_BY_PRIORITY = {
    CasePriority.CRITICAL: SlaTier.CRITICAL_4HR,
    CasePriority.HIGH: SlaTier.HIGH_8HR,
    CasePriority.MEDIUM: SlaTier.MEDIUM_48HR,
    CasePriority.LOW: SlaTier.LOW_5DAY,
}


SLA_HOURS_MATRIX = {
    (StoreTier.FLAGSHIP, CasePriority.CRITICAL): 2,
    (StoreTier.FLAGSHIP, CasePriority.HIGH): 4,

    (StoreTier.HIGH_VOLUME, CasePriority.CRITICAL): 4,
    (StoreTier.HIGH_VOLUME, CasePriority.HIGH): 8,

    (StoreTier.STANDARD, CasePriority.CRITICAL): 8,
    (StoreTier.STANDARD, CasePriority.HIGH): 24,
}


DEFAULT_SLA_HOURS = {
    CasePriority.CRITICAL: 8,
    CasePriority.HIGH: 24,
    CasePriority.MEDIUM: 48,
    CasePriority.LOW: 120,
}


class GetSlaTargetInput(BaseModel):
    """Input model for SLA calculation."""

    model_config = ConfigDict(extra="forbid")

    priority: CasePriority = Field(
        ...,
        description="Case priority.",
        examples=["critical"],
    )
    store_tier: StoreTier = Field(
        ...,
        description="Store tier.",
        examples=["flagship"],
    )


class GetSlaTargetOutput(BaseModel):
    """Output model for SLA calculation."""

    model_config = ConfigDict(extra="forbid")

    sla_tier: SlaTier = Field(
        ...,
        description="Calculated SLA tier.",
    )
    sla_hours: int = Field(
        ...,
        description="Target response time in hours.",
    )
    escalation_threshold_hours: int = Field(
        ...,
        description="Escalation threshold in hours (75% of SLA).",
    )


class GetSlaTargetTool(Tool):
    """Calculate SLA target based on priority and store tier."""

    @property
    def name(self) -> str:
        return "get_sla_target"

    @property
    def description(self) -> str:
        return "Calculates the appropriate SLA response target based on priority and store tier." \
        "Returns target hours and escalation threshold."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetSlaTargetInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetSlaTargetOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetSlaTargetInput,
    ) -> GetSlaTargetOutput:

        sla_tier = SLA_TIER_BY_PRIORITY[request.priority]

        sla_hours = SLA_HOURS_MATRIX.get(
            (request.store_tier, request.priority),
            DEFAULT_SLA_HOURS[request.priority],
        )

        escalation_threshold = int(sla_hours * 0.75)

        return GetSlaTargetOutput(
            sla_tier=sla_tier,
            sla_hours=sla_hours,
            escalation_threshold_hours=escalation_threshold,
        )
