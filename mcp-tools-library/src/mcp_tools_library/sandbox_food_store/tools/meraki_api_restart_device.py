from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import NetworkDevice, NetworkDeviceStatus


class RestartDeviceInput(BaseModel):
    """Input model for restart_device tool."""

    model_config = ConfigDict(extra="forbid")

    device_serial: str = Field(..., description="Device serial number", examples=["Q2HP-XXXX-XXXX"])


class RestartDeviceOutput(BaseModel):
    """Output model for restart_device tool."""

    model_config = ConfigDict(extra="forbid")

    success: bool = Field(..., description="True if restart command was sent.")
    estimated_downtime_minutes: int = Field(
        ...,
        description="Expected minutes until device is back online (typically 3-5).",
    )


class RestartDeviceTool(Tool):
    """Tool for initiating a remote restart of a network device."""

    @property
    def name(self) -> str:
        return "meraki_api_restart_device"

    @property
    def description(self) -> str:
        return (
            "Initiates a restart of a network device. Device will be offline for "
            "approximately 3-5 minutes during restart."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return RestartDeviceInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return RestartDeviceOutput

    async def run(self, db: InMemoryDatabase, request: RestartDeviceInput) -> RestartDeviceOutput:
        all_devices = db.get_all(NetworkDevice)
        device = next((d for d in all_devices if d.device_serial == request.device_serial), None)

        if device is None:
            raise Tool.ExecutionError(
                f"Device not found: device_serial='{request.device_serial}'",
            )

        if device.status == NetworkDeviceStatus.OFFLINE:
            raise Tool.ExecutionError(
                f"Device is already offline: device_serial='{request.device_serial}'",
            )

        device.status = NetworkDeviceStatus.OFFLINE
        device.uptime_hours = None
        device.clients_connected = None
        db.update(device)

        return RestartDeviceOutput(success=True, estimated_downtime_minutes=4)
