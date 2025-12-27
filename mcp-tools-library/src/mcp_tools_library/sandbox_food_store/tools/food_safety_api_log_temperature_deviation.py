from datetime import datetime
from typing import Type

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import (
    Asset,
    TemperatureLog,
    TemperatureAlertStatus,
)


class LogTemperatureDeviationInput(BaseModel):
    """Input model for logging a temperature deviation."""

    model_config = ConfigDict(extra="forbid")

    asset_id: str = Field(
        ...,
        description="Asset identifier for refrigeration equipment.",
        examples=["AST-00012345"],
    )
    store_number: str = Field(
        ...,
        description="Store number where the asset is located.",
        examples=["STR-00001234"],
    )
    current_temp_f: int = Field(
        ...,
        description="Measured temperature in Fahrenheit.",
        examples=[47],
    )
    required_temp_min_f: int = Field(
        ...,
        description="Minimum allowed temperature in Fahrenheit.",
        examples=[33],
    )
    required_temp_max_f: int = Field(
        ...,
        description="Maximum allowed temperature in Fahrenheit.",
        examples=[40],
    )
    timestamp: datetime = Field(
        ...,
        description="Timestamp when the deviation occurred.",
        examples=["2025-12-05T14:30:00Z"],
    )


class LogTemperatureDeviationOutput(BaseModel):
    """Output model for logging a temperature deviation."""

    model_config = ConfigDict(extra="forbid")

    deviation_id: str = Field(
        ...,
        description="Generated deviation record ID.",
        examples=["TEMP-DEV-000006"],
    )
    alert_status: TemperatureAlertStatus = Field(
        ...,
        description="Initial alert status for the deviation.",
    )


class LogTemperatureDeviationTool(Tool):
    """Log a temperature deviation incident for food safety compliance."""

    @property
    def name(self) -> str:
        return "food_safety_api_log_temperature_deviation"

    @property
    def description(self) -> str:
        return (
            "Records a temperature deviation for audit and compliance tracking. "
            "Used when refrigeration equipment exceeds safe temperature thresholds."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return LogTemperatureDeviationInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return LogTemperatureDeviationOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: LogTemperatureDeviationInput,
    ) -> LogTemperatureDeviationOutput:

        asset = db.get_by_id(Asset, request.asset_id)
        if asset is None:
            raise Tool.ExecutionError(
                f"Asset {request.asset_id} not found"
            )

        existing_ids = {
            log.id for log in db.get_all(TemperatureLog)
        }

        counter = 1
        while True:
            deviation_id = f"TEMP-DEV-{counter:06d}"
            if deviation_id not in existing_ids:
                break
            counter += 1

        deviation = TemperatureLog(
            id=deviation_id,
            asset_id=request.asset_id,
            store_number=request.store_number,
            timestamp=request.timestamp,
            current_temp_f=request.current_temp_f,
            required_temp_min_f=request.required_temp_min_f,
            required_temp_max_f=request.required_temp_max_f,
            is_deviation=True,
            alert_status=TemperatureAlertStatus.ACTIVE,
            deviation_duration_minutes=None,
        )

        db.create(deviation)

        return LogTemperatureDeviationOutput(
            deviation_id=deviation_id,
            alert_status=TemperatureAlertStatus.ACTIVE,
        )
