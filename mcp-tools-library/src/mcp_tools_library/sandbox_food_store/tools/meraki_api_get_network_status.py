from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import NetworkDevice, NetworkDeviceStatus


class GetNetworkStatusInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(..., description="Store number (STR-########)", examples=["STR-00001234"])


class GetNetworkStatusOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    overall_status: NetworkDeviceStatus = Field(..., description="Overall network health status.")
    devices_online: int = Field(..., description="Count of online network devices.")
    devices_offline: int = Field(..., description="Count of offline network devices.")
    bandwidth_usage_percent: Optional[int] = Field(
        None, description="Current bandwidth utilization percentage."
    )


class GetNetworkStatusTool(Tool):
    @property
    def name(self) -> str:
        return "meraki_api_get_network_status"

    @property
    def description(self) -> str:
        return (
            "Retrieves the network health status for a store including how many devices "
            "are online/offline and bandwidth usage."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetNetworkStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetNetworkStatusOutput

    async def run(self, db: InMemoryDatabase, request: GetNetworkStatusInput) -> GetNetworkStatusOutput:
        all_devices = db.get_all(NetworkDevice)
        store_devices = [d for d in all_devices if d.store_number == request.store_number]

        if not store_devices:
            raise Tool.ExecutionError(
                f"Store not found or no network devices configured: store_number='{request.store_number}'",
            )

        devices_online = sum(1 for d in store_devices if d.status == NetworkDeviceStatus.ONLINE)
        devices_offline = sum(1 for d in store_devices if d.status == NetworkDeviceStatus.OFFLINE)
        devices_degraded = sum(1 for d in store_devices if d.status == NetworkDeviceStatus.DEGRADED)

        if devices_offline > 0 or devices_degraded > 0:
            overall_status = (
                NetworkDeviceStatus.DEGRADED
                if devices_online > 0
                else NetworkDeviceStatus.OFFLINE
            )
        else:
            overall_status = NetworkDeviceStatus.ONLINE

        return GetNetworkStatusOutput(
            overall_status=overall_status,
            devices_online=devices_online,
            devices_offline=devices_offline,
        )
