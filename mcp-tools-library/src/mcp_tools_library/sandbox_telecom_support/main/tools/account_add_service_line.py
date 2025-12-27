"""Tool implementation for removing a service line."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import (
    ActivationStatus,
    CustomerProfile,
    Plan,
    BillingAccount,
    LineStatus,
    ServiceType,
    ServiceLine,
    ServiceActivation,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class AddServiceLineInput(BaseModel):
    """Input for add_service_line tool."""

    model_config = ConfigDict(extra="forbid")

    billing_account_id: str = Field(
        ...,
        description="Billing account to which the service line will be added.",
        examples=["BILL-12345678"],
    )

    customer_profile_id: str = Field(
        ...,
        description="Customer profile owning the service line.",
        examples=["CUST-12345678"],
    )

    service_type: ServiceType = Field(
        ...,
        description="Type of service for the new line.",
        examples=[ServiceType.mobile],
    )

    plan_id: str = Field(
        ...,
        description="Service plan assigned to the new line.",
        examples=["PLAN-12345678"],
    )

    device_id: Optional[str] = Field(
        None,
        description="Optional device assigned to the service line (BYOD supported).",
        examples=["DEV-12345678"],
    )

    service_address_line1: Optional[str] = Field(
        None,
        description="Service address line 1 (required for home internet).",
        examples=["123 Main St"],
    )

    service_city: Optional[str] = Field(
        None,
        description="Service city (required for home internet).",
        examples=["Chicago"],
    )

    service_state: Optional[str] = Field(
        None,
        description="Service state (required for home internet).",
        examples=["IL"],
    )

    service_zip: Optional[str] = Field(
        None,
        description="Service ZIP code (required for home internet).",
        examples=["60601"],
    )


class AddServiceLineOutput(BaseModel):
    """Output for add_service_line tool."""

    model_config = ConfigDict(extra="forbid")

    line_id: str = Field(
        ...,
        description="ID of the created service line.",
        examples=["LINE-00000042"],
    )

    activation_id: str = Field(
        ...,
        description="ID of the created service activation record.",
        examples=["ACTV-00000042"],
    )


class AddServiceLineTool(Tool):
    """Tool implementation for adding a service line."""

    @property
    def name(self) -> str:
        return "account_add_service_line"

    @property
    def description(self) -> str:
        return (
            "Creates a new service line for a billing account, typically for adding a line to a family plan or adding home internet to an existing mobile account. "
            "Creates service activation record and may require plan selection and device assignment."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return AddServiceLineInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return AddServiceLineOutput


    async def run(
        self,
        db: InMemoryDatabase,
        request: AddServiceLineInput,
    ) -> AddServiceLineOutput:
        """Add a new service line."""
        try:
            now = FIXED_CURRENT_TIME

            billing_account = db.get_by_id(BillingAccount, request.billing_account_id)
            if not billing_account:
                raise Tool.ExecutionError(
                    f"Billing account not found: {request.billing_account_id}"
                )

            customer_profile = db.get_by_id(
                CustomerProfile, request.customer_profile_id
            )
            if not customer_profile:
                raise Tool.ExecutionError(
                    f"Customer profile not found: {request.customer_profile_id}"
                )

            plan = db.get_by_id(Plan, request.plan_id)
            if not plan:
                raise Tool.ExecutionError(f"Plan not found: {request.plan_id}")

            # Hard guard: home internet requires address
            if request.service_type == ServiceType.home_internet:
                missing = [
                    f
                    for f in (
                        request.service_address_line1,
                        request.service_city,
                        request.service_state,
                        request.service_zip,
                    )
                    if not f
                ]
                if missing:
                    raise Tool.ExecutionError(
                        "Service address fields are required for home internet service."
                    )

            # --- Generate LINE ID ---
            existing_line_ids = {l.line_id for l in db.get_all(ServiceLine)}
            counter = 0
            while True:
                line_id = f"LINE-{counter:08d}"
                if line_id not in existing_line_ids:
                    break
                counter += 1

            service_line = ServiceLine(
                line_id=line_id,
                billing_account_id=request.billing_account_id,
                customer_profile_id=request.customer_profile_id,
                line_status=LineStatus.pending_activation,
                service_type=request.service_type,
                phone_number=None,
                plan_id=request.plan_id,
                device_id=request.device_id,
                contract_end_date=None,
                service_address_line1=request.service_address_line1,
                service_address_line2=None,
                service_city=request.service_city,
                service_state=request.service_state,
                service_zip=request.service_zip,
                activated_at=None,
                created_at=now,
                updated_at=now,
            )
            db.create(service_line)

            # --- Generate ACTV ID ---
            existing_actv_ids = {a.activation_id for a in db.get_all(ServiceActivation)}
            counter = 0
            while True:
                activation_id = f"ACTV-{counter:08d}"
                if activation_id not in existing_actv_ids:
                    break
                counter += 1

            activation = ServiceActivation(
                activation_id=activation_id,
                billing_account_id=request.billing_account_id,
                customer_profile_id=request.customer_profile_id,
                service_type=request.service_type,
                plan_id=request.plan_id,
                device_id=request.device_id,
                activation_status=ActivationStatus.pending,
                activation_fee=Decimal("49.99"),
                service_address_line1=request.service_address_line1,
                service_city=request.service_city,
                service_state=request.service_state,
                service_zip=request.service_zip,
                scheduled_activation_date=None,
            )
            db.create(activation)

            return AddServiceLineOutput(
                line_id=line_id,
                activation_id=activation_id,
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(
                f"Failed to add service line: {str(e)}"
            )
