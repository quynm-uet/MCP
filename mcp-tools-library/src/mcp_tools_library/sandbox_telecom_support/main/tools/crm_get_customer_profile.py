from typing import Optional, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import CustomerProfile


class GetCustomerProfileInput(BaseModel):
    """Input model for retrieving a customer profile."""

    model_config = ConfigDict(extra="forbid")

    customer_profile_id: Optional[str] = Field(
        None,
        description="Customer profile identifier.",
        examples=["CUST-00000001"]
    )

    email: Optional[str] = Field(
        None,
        description="Customer email address.",
        examples=["customer@example.com"]
    )

    phone: Optional[str] = Field(
        None,
        description="Customer phone number.",
        examples=["+15551234567"]
    )


class GetCustomerProfileOutput(BaseModel):
    """Output model for retrieving a customer profile."""

    model_config = ConfigDict(extra="forbid")

    customer_profile: CustomerProfile = Field(
        ...,
        description="Complete customer profile record."
    )


class GetCustomerProfileTool(Tool):
    """Retrieve a complete customer profile from CRM."""

    @property
    def name(self) -> str:
        return "crm_get_customer_profile"

    @property
    def description(self) -> str:
        return (
            "Fetches a complete customer profile from the CRM system using customer profile ID, email, or phone number. "
            "Returns account status, credit information, service region, billing address, and communication preferences."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetCustomerProfileInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetCustomerProfileOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetCustomerProfileInput,
    ) -> GetCustomerProfileOutput:

        profiles = db.get_all(CustomerProfile)

        if request.customer_profile_id:
            profile = next(
                (
                    p for p in profiles
                    if p.customer_profile_id == request.customer_profile_id
                ),
                None,
            )
            if profile:
                return GetCustomerProfileOutput(customer_profile=profile)

        if request.email:
            profile = next(
                (p for p in profiles if p.email == request.email),
                None,
            )
            if profile:
                return GetCustomerProfileOutput(customer_profile=profile)

        if request.phone:
            profile = next(
                (p for p in profiles if p.phone == request.phone),
                None,
            )
            if profile:
                return GetCustomerProfileOutput(customer_profile=profile)

        raise Tool.ExecutionError("Customer profile not found")
