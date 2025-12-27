from typing import Type
from pydantic import BaseModel, Field
from mcp_core import Tool, InMemoryDatabase
from ...crm_api.models import CustomerProfile


class GetCustomerProfileInput(BaseModel):
    """Input model for retrieving a complete customer profile."""

    customer_id: str = Field(
        ...,
        description="Customer identifier in CUS-######## format.",
        examples=["CUS-00012345"]
    )


class GetCustomerProfileOutput(BaseModel):
    """Output model containing the full customer profile."""

    customer_data: CustomerProfile = Field(
        ...,
        description="Complete customer profile record loaded from the database."
    )


class CrmApiGetCustomerProfileTool(Tool):
    """Retrieve complete customer profile and history."""

    @property
    def name(self) -> str:
        return "get_customer_profile"

    @property
    def description(self) -> str:
        return (
            "Fetches comprehensive customer information including booking history "
            "metrics, lifetime value, loyalty status, preferences, and special notes."
            "Essential for personalizing support and applying customer-specific policies."
        )

    @property
    def summary(self) -> str:
        return "Retrieve complete customer profile and history."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetCustomerProfileInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetCustomerProfileOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetCustomerProfileInput
    ) -> GetCustomerProfileOutput:
        """Retrieve full customer profile using customer_id."""

        customer_id = request.customer_id

        if not isinstance(customer_id, str) or not customer_id.strip():
            raise self.ExecutionError("Invalid customer_id parameter.")

        profiles = db.get_all(CustomerProfile)
        profile = next(
            (p for p in profiles if p.customer_id == customer_id),
            None
        )

        if profile is None:
            raise self.ExecutionError("Customer not found.")

        return GetCustomerProfileOutput(customer_data=profile)
