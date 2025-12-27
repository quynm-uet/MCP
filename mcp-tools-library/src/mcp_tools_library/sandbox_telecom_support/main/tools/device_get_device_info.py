from typing import Optional, Type
from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase
from ..models import Device


class GetDeviceInfoInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    device_id: Optional[str] = Field(
        None,
        description="Unique device identifier.",
        examples=["DEV-00000001"],
    )
    line_id: Optional[str] = Field(
        None,
        description="Service line identifier associated with the device.",
        examples=["LINE-0001"],
    )
    imei: Optional[str] = Field(
        None,
        description="IMEI number of the device.",
        examples=["111111111111111"],
    )
    serial_number: Optional[str] = Field(
        None,
        description="Manufacturer serial number of the device.",
        examples=["SN-IP13-001"],
    )


class GetDeviceInfoOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    device: Optional[Device] = Field(
        ...,
        description="Device information if found, otherwise null.",
    )


class GetDeviceInfoTool(Tool):
    @property
    def name(self) -> str:
        return "device_get_device_info"

    @property
    def description(self) -> str:
        return "Fetches comprehensive device information from the device management system using device ID, line ID, IMEI, or serial number. " \
        "Returns device specifications, warranty status, protection plan status, and condition."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetDeviceInfoInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetDeviceInfoOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetDeviceInfoInput,
    ) -> GetDeviceInfoOutput:

        devices = db.get_all(Device)

        def match(d: Device) -> bool:
            if request.device_id:
                return d.device_id == request.device_id
            if request.line_id:
                return d.line_id == request.line_id
            if request.imei:
                return d.imei == request.imei
            if request.serial_number:
                return d.serial_number == request.serial_number
            return False

        for d in devices:
            if match(d):
                return GetDeviceInfoOutput(device=d)

        return GetDeviceInfoOutput(device=None)
