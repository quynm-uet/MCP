from typing import Optional, Type
from datetime import datetime, timezone
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import (
    ServiceActivation,
    ServiceLine,
    ServiceType,
    ActivationStatus,
    LineStatus,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class InitiateServiceActivationInput(BaseModel):
    """Input model for initiating a service activation."""

    model_config = ConfigDict(extra="forbid")

    customer_profile_id: str = Field(
        ...,
        description="Customer profile identifier.",
        examples=["CUST-00000001"],
    )

    billing_account_id: Optional[str] = Field(
        None,
        description="Billing account identifier associated with the service.",
        examples=["BILL-00000001"],
    )

    service_type: ServiceType = Field(
        ...,
        description="Type of service to activate.",
        examples=[ServiceType.mobile],
    )

    plan_id: str = Field(
        ...,
        description="Service plan identifier.",
        examples=["PLAN-MOB-001"],
    )

    device_id: Optional[str] = Field(
        None,
        description="Device identifier to assign to the service.",
        examples=["DEV-00000001"],
    )

    activation_fee: Optional[Decimal] = Field(
        None,
        description="Activation fee charged for the service.",
        examples=[Decimal("35.00")],
    )

    service_address_line1: Optional[str] = Field(
        None,
        description="Service address line 1. Required for home internet service.",
        examples=["123 Main St"],
    )

    service_city: Optional[str] = Field(
        None,
        description="Service city.",
        examples=["Chicago"],
    )

    service_state: Optional[str] = Field(
        None,
        description="Service state.",
        examples=["IL"],
    )

    service_zip: Optional[str] = Field(
        None,
        description="Service ZIP or postal code.",
        examples=["60601"],
    )

    scheduled_activation_date: Optional[datetime] = Field(
        None,
        description="Scheduled activation date for the service.",
        examples=["2024-11-20T00:00:00"],
    )


class InitiateServiceActivationOutput(BaseModel):
    """Output model for initiating a service activation."""

    model_config = ConfigDict(extra="forbid")

    activation_id: str = Field(
        ...,
        description="Identifier of the created service activation."
    )

    line_id: Optional[str] = Field(
        None,
        description="Identifier of the created service line, if applicable."
    )


class InitiateServiceActivationTool(Tool):
    """Initiate a new service activation for a customer."""

    @property
    def name(self) -> str:
        return "activation_initiate_service_activation"

    @property
    def description(self) -> str:
        return (
            "Creates a new service activation record for activating mobile or home internet service. "
            "Handles plan assignment, device assignment, SIM card provisioning, and service address configuration."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return InitiateServiceActivationInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return InitiateServiceActivationOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: InitiateServiceActivationInput,
    ) -> InitiateServiceActivationOutput:

        if request.service_type == ServiceType.home_internet:
            if not all([
                request.service_address_line1,
                request.service_city,
                request.service_state,
                request.service_zip,
            ]):
                raise Tool.ExecutionError(
                    "Service address is required for home internet activation"
                )

        # Generate unique activation ID
        activations = db.get_all(ServiceActivation)
        existing_activation_ids = {a.activation_id for a in activations}
        counter = 0
        while True:
            activation_id = f"ACT-NEW-{counter:06d}"
            if activation_id not in existing_activation_ids:
                break
            counter += 1

        activation = ServiceActivation(
            activation_id=activation_id,
            customer_profile_id=request.customer_profile_id,
            billing_account_id=request.billing_account_id,
            service_type=request.service_type,
            plan_id=request.plan_id,
            device_id=request.device_id,
            activation_status=ActivationStatus.pending,
            activation_fee=request.activation_fee or Decimal("35.00"),
            service_address_line1=request.service_address_line1,
            service_city=request.service_city,
            service_state=request.service_state,
            service_zip=request.service_zip,
            scheduled_activation_date=request.scheduled_activation_date,
        )

        db.create(activation)

        line_id: Optional[str] = None
        if request.billing_account_id:
            # Generate unique line ID
            lines = db.get_all(ServiceLine)
            existing_line_ids = {l.line_id for l in lines}
            counter = 0
            while True:
                line_id = f"LINE-NEW-{counter:06d}"
                if line_id not in existing_line_ids:
                    break
                counter += 1

            line = ServiceLine(
                line_id=line_id,
                billing_account_id=request.billing_account_id,
                customer_profile_id=request.customer_profile_id,
                line_status=LineStatus.pending_activation,
                service_type=request.service_type,
                plan_id=request.plan_id,
                device_id=request.device_id,
                phone_number=None,
                contract_end_date=None,
                service_address_line1=request.service_address_line1,
                service_address_line2=None,
                service_city=request.service_city,
                service_state=request.service_state,
                service_zip=request.service_zip,
                activated_at=None,
                created_at=FIXED_CURRENT_TIME,
                updated_at=FIXED_CURRENT_TIME,
            )
            db.create(line)

        return InitiateServiceActivationOutput(
            activation_id=activation_id,
            line_id=line_id,
        )
