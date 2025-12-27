from datetime import datetime
from typing import Type, Optional, List

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import (
    Asset,
    TemperatureLog,
)


class GetTemperatureLogInput(BaseModel):
    """Input model for retrieving temperature logs for an asset."""

    model_config = ConfigDict(extra="forbid")

    asset_id: str = Field(
        ...,
        description="Asset identifier for refrigeration equipment.",
        examples=["AST-00012345"],
    )
    start_date: Optional[datetime] = Field(
        None,
        description="Start of date range for temperature logs.",
        examples=["2025-12-01T00:00:00Z"],
    )
    end_date: Optional[datetime] = Field(
        None,
        description="End of date range for temperature logs.",
        examples=["2025-12-07T23:59:59Z"],
    )


class GetTemperatureLogOutput(BaseModel):
    """Output model for temperature log retrieval."""

    model_config = ConfigDict(extra="forbid")

    temperature_readings: List[TemperatureLog] = Field(
        ...,
        description=(
            "Array of temperature log records including timestamps, "
            "measured temperatures, deviation flags, and alert status."
        ),
    )


class GetTemperatureLogTool(Tool):
    """Retrieve temperature history for refrigeration equipment."""

    @property
    def name(self) -> str:
        return "food_safety_api_get_temperature_log"

    @property
    def description(self) -> str:
        return (
            "Retrieves temperature history for refrigeration equipment, including any deviations and alerts."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTemperatureLogInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTemperatureLogOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetTemperatureLogInput,
    ) -> GetTemperatureLogOutput:

        asset = db.get_by_id(Asset, request.asset_id)
        if asset is None:
            raise Tool.ExecutionError(
                f"Asset {request.asset_id} not found"
            )

        logs = [
            log
            for log in db.get_all(TemperatureLog)
            if log.asset_id == request.asset_id
        ]

        if request.start_date is not None:
            logs = [
                log
                for log in logs
                if log.timestamp >= request.start_date
            ]

        if request.end_date is not None:
            logs = [
                log
                for log in logs
                if log.timestamp <= request.end_date
            ]

        if not logs:
            raise Tool.ExecutionError(
                f"No temperature readings found for asset {request.asset_id}"
            )

        logs.sort(key=lambda l: l.timestamp, reverse=True)

        return GetTemperatureLogOutput(
            temperature_readings=logs
        )
