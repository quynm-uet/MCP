from typing import List, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import ServiceLine, LineStatus


class GetServiceLinesInput(BaseModel):
    """Input for get_service_lines tool."""

    model_config = ConfigDict(
        extra="forbid",
    )

    billing_account_id: Optional[str] = Field(
        None,
        description=(
            "Billing account identifier used to retrieve all service lines "
            "associated with a specific billing account."
        ),
        examples=["BILL-12345678"],
    )

    customer_profile_id: Optional[str] = Field(
        None,
        description=(
            "Customer profile identifier used to retrieve all service lines "
            "belonging to a specific customer."
        ),
        examples=["CUST-12345678"],
    )

    line_id: Optional[str] = Field(
        None,
        description=(
            "Unique service line identifier. "
            "When provided, the result is limited to the specified service line."
        ),
        examples=["LINE-12345678"],
    )

    line_status: Optional[LineStatus] = Field(
        None,
        description=(
            "Operational status of the service line used for filtering results "
            "(e.g., Active, Suspended, Disconnected)."
        ),
        examples=["Active"],
    )


class ServiceLineOutput(BaseModel):
    """Serialized service line object."""

    model_config = ConfigDict(
        extra="forbid",
        use_enum_values=True,
    )

    line_id: str = Field(
        ...,
        description="Unique identifier of the service line.",
        examples=["LINE-00000001"],
    )

    billing_account_id: str = Field(
        ...,
        description="Billing account associated with the service line.",
        examples=["BILL-12345678"],
    )

    customer_profile_id: str = Field(
        ...,
        description="Customer profile owning the service line.",
        examples=["CUST-12345678"],
    )

    line_status: str = Field(
        ...,
        description="Current operational status of the service line.",
        examples=["Active"],
    )

    service_type: str = Field(
        ...,
        description="Type of service provided by this line.",
        examples=["Mobile Service"],
    )

    phone_number: Optional[str] = Field(
        None,
        description="Assigned phone number for mobile service lines.",
        examples=["+1-555-123-4567"],
    )

    plan_id: Optional[str] = Field(
        None,
        description="Identifier of the active service plan.",
        examples=["PLAN-00000001"],
    )

    device_id: Optional[str] = Field(
        None,
        description="Identifier of the device associated with the service line.",
        examples=["DEV-00000001"],
    )

    contract_end_date: Optional[str] = Field(
        None,
        description="ISO 8601 timestamp of the contract end date, if applicable.",
        examples=["2026-01-01T00:00:00Z"],
    )

    service_address_line1: Optional[str] = Field(
        None,
        description="Primary service address line.",
        examples=["123 Main St"],
    )

    service_address_line2: Optional[str] = Field(
        None,
        description="Secondary service address line.",
        examples=["Apt 4B"],
    )

    service_city: Optional[str] = Field(
        None,
        description="City of the service address.",
        examples=["New York"],
    )

    service_state: Optional[str] = Field(
        None,
        description="State or region of the service address.",
        examples=["NY"],
    )

    service_zip: Optional[str] = Field(
        None,
        description="Postal code of the service address.",
        examples=["10001"],
    )

    activated_at: Optional[str] = Field(
        None,
        description="ISO 8601 timestamp when the service line was activated.",
        examples=["2024-01-15T10:00:00Z"],
    )


class GetServiceLinesOutput(BaseModel):
    """Output for get_service_lines tool."""

    model_config = ConfigDict(
        extra="forbid",
    )

    service_lines: List[ServiceLineOutput] = Field(
        ...,
        description="List of service lines matching the provided filters.",
    )


class GetServiceLinesTool(Tool):
    """Tool implementation for retrieving service lines."""

    @property
    def name(self) -> str:
        return "account_get_service_lines"

    @property
    def description(self) -> str:
        return (
            "Retrieve service lines associated with a billing account or customer profile. "
            "Fetches all service lines (mobile lines or home internet services) for a billing account "
            "or customer profile, including line status, plan details, device information, and service addresses."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetServiceLinesInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetServiceLinesOutput

    async def run(self, db: InMemoryDatabase, request: GetServiceLinesInput) -> GetServiceLinesOutput:
        """Retrieve service lines by filters."""
        try:
            all_lines = db.get_all(ServiceLine)

            filtered_lines = []
            for line in all_lines:
                if request.line_id:
                    if line.line_id == request.line_id:
                        filtered_lines.append(line)
                    continue

                if request.billing_account_id:
                    if line.billing_account_id != request.billing_account_id:
                        continue

                if request.customer_profile_id:
                    if line.customer_profile_id != request.customer_profile_id:
                        continue

                if request.line_status:
                    if line.line_status.value != request.line_status:
                        continue

                filtered_lines.append(line)

            service_lines_output = [
                ServiceLineOutput(
                    line_id=line.line_id,
                    billing_account_id=line.billing_account_id,
                    customer_profile_id=line.customer_profile_id,
                    line_status=line.line_status.value,
                    service_type=line.service_type.value,
                    phone_number=line.phone_number,
                    plan_id=line.plan_id,
                    device_id=line.device_id,
                    contract_end_date=(
                        line.contract_end_date.isoformat()
                        if line.contract_end_date else None
                    ),
                    service_address_line1=line.service_address_line1,
                    service_address_line2=line.service_address_line2,
                    service_city=line.service_city,
                    service_state=line.service_state,
                    service_zip=line.service_zip,
                    activated_at=(
                        line.activated_at.isoformat()
                        if line.activated_at else None
                    ),
                )
                for line in filtered_lines
            ]

            return GetServiceLinesOutput(service_lines=service_lines_output)

        except Tool.ExecutionError:
            raise
        except Exception as e:
            error_message = f"Failed to retrieve service lines: {str(e)}"
            raise Tool.ExecutionError(error_message)
