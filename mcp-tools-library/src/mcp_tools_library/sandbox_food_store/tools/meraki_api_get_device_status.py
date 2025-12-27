from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import NetworkDevice, NetworkDeviceStatus


class GetDeviceStatusInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    device_serial: str = Field(..., description="Device serial number", examples=["Q2HP-XXXX-XXXX"])


class GetDeviceStatusOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    device_data: dict = Field(
        ...,
        description=(
            "Network device record with id, device_serial, store_number, device_type, "
            "status, uptime_hours, clients_connected, last_seen."
        ),
    )


class GetDeviceStatusTool(Tool):
    @property
    def name(self) -> str:
        return "meraki_api_get_device_status"

    @property
    def description(self) -> str:
        return (
            "Retrieves detailed status for a specific network device including uptime, "
            "connected clients, and last seen timestamp."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetDeviceStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetDeviceStatusOutput

    async def run(self, db: InMemoryDatabase, request: GetDeviceStatusInput) -> GetDeviceStatusOutput:
        all_devices = db.get_all(NetworkDevice)
        device = next((d for d in all_devices if d.device_serial == request.device_serial), None)

        if device is None:
            raise Tool.ExecutionError(
                f"Device not found: device_serial='{request.device_serial}'",
            )

        return GetDeviceStatusOutput(device_data=device.model_dump(mode="json"))