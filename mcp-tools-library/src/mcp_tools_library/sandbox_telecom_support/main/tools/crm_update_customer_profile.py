from typing import Optional, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import CustomerProfile


class UpdateCustomerProfileInput(BaseModel):
    """Input model for updating a customer profile."""

    model_config = ConfigDict(extra="forbid")

    customer_profile_id: str = Field(
        ...,
        description="Unique customer profile identifier.",
        examples=["CUST-00000001"],
    )

    billing_address_line1: Optional[str] = Field(
        None,
        description="First line of the customer's billing address.",
        examples=["123 Main St"],
    )

    billing_address_line2: Optional[str] = Field(
        None,
        description="Second line of the customer's billing address, such as apartment or suite number.",
        examples=["Apt 4B"],
    )

    billing_city: Optional[str] = Field(
        None,
        description="City associated with the customer's billing address.",
        examples=["Chicago"],
    )

    billing_state: Optional[str] = Field(
        None,
        description="State or province associated with the billing address.",
        examples=["IL"],
    )

    billing_zip: Optional[str] = Field(
        None,
        description="ZIP or postal code for the billing address.",
        examples=["60601"],
    )

    preferences_paperless_billing: Optional[bool] = Field(
        None,
        description="Indicates whether the customer has enabled paperless billing.",
        examples=[True],
    )

    preferences_communication_email: Optional[bool] = Field(
        None,
        description="Indicates whether the customer agrees to receive communications via email.",
        examples=[True],
    )

    preferences_communication_sms: Optional[bool] = Field(
        None,
        description="Indicates whether the customer agrees to receive communications via SMS.",
        examples=[False],
    )


class UpdateCustomerProfileOutput(BaseModel):
    """Output model for updating a customer profile."""

    model_config = ConfigDict(extra="forbid")

    customer_profile: CustomerProfile = Field(
        ...,
        description="Updated customer profile record."
    )


class UpdateCustomerProfileTool(Tool):
    """Update customer profile information."""

    @property
    def name(self) -> str:
        return "crm_update_customer_profile"

    @property
    def description(self) -> str:
        return (
            "Updates customer profile fields such as billing address, contact information, "
            "or communication preferences. Used for account information updates and preference changes."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateCustomerProfileInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateCustomerProfileOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: UpdateCustomerProfileInput,
    ) -> UpdateCustomerProfileOutput:

        profile = db.get_by_id(
            CustomerProfile,
            request.customer_profile_id,
        )

        if profile is None:
            raise Tool.ExecutionError("Customer profile not found")

        update_data = request.model_dump(
            exclude={"customer_profile_id"},
            exclude_none=True,
        )

        updated_profile = profile.model_copy(update=update_data)
        db.update(updated_profile)

        return UpdateCustomerProfileOutput(
            customer_profile=updated_profile
        )
